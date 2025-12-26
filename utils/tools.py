import pandas as pd
import smtplib
from typing import Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from langchain_core.tools import tool
from utils.config import SENDER_EMAIL, SENDER_PASSWORD, RECEIVER_EMAILS
from utils.data_loader import df, retriever
from datetime import datetime
import os

# --- INTERNAL HELPER: LOGGING ---
def log_order_to_excel(car_details: str, user_info: str, customer_message: str):
    """
    Parses order details and appends them to 'data/Orders_Database.xlsx'.
    """
    filename = "data/Orders_Database.xlsx"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 1. Prepare Dictionary
    order_data = {
        "Order_Date": timestamp,
        "User_Info": user_info,
        "Message": customer_message,
        "Full_Car_String": car_details # Backup column
    }

    # 2. Smart Parse 'Key: Value' pairs from car_details
    # Example Input: "Brand: Tata, Model: Tiago, Year: 2022"
    items = [item.strip() for item in car_details.split(',')]
    for item in items:
        if ":" in item:
            # Split "Brand: Tata" -> Key="Brand", Value="Tata"
            key, val = item.split(':', 1)
            clean_key = key.strip().replace(" ", "_").title()
            order_data[clean_key] = val.strip()
        else:
            # Handle raw items (e.g. "Manual", "CNG")
            if "Other_Specs" not in order_data:
                order_data["Other_Specs"] = ""
            order_data["Other_Specs"] += item + ", "

    # 3. Create DataFrame
    new_row = pd.DataFrame([order_data])
    
    # 4. Append to Excel
    if os.path.exists(filename):
        try:
            existing_df = pd.read_excel(filename)
            # Combine and save
            updated_df = pd.concat([existing_df, new_row], ignore_index=True)
            updated_df.to_excel(filename, index=False)
        except Exception as e:
            print(f"Logging Error: {e}") # Non-blocking error
    else:
        new_row.to_excel(filename, index=False)



@tool
def search_car_inventory(query: str):
    """Finds cars based on description (SUV, Hatchback, Cheap, etc)."""
    docs = retriever.invoke(query)
    if not docs: return "No cars found."
    results = "Matches:\n"
    for doc in docs:
        meta = doc.metadata
        results += f"- {meta.get('make_year')} {meta.get('brand')} {meta.get('model')} | Price: {meta.get('price')}\n"
    return results

@tool
def filter_dataset(
    brand: Optional[str] = None,
    model_keyword: Optional[str] = None,
    min_price: Optional[str] = None,
    max_price: Optional[str] = None,
    transmission: Optional[str] = None,
    fuel_type: Optional[str] = None,
    min_year: Optional[str] = None,
    max_km: Optional[str] = None,
    owner_type: Optional[str] = None,
    reg_state: Optional[str] = None,
    min_engine_capacity: Optional[str] = None,
    max_engine_capacity: Optional[str] = None,
    min_overall_cost: Optional[str] = None,
    max_overall_cost: Optional[str] = None,
    has_insurance: Optional[str] = None,
    spare_key: Optional[str] = None,
    title_keyword: Optional[str] = None,
    sort_by: Optional[str] = "price_asc"
):
    """Advanced filtering tool. Args accept text strings to prevent errors."""
    filtered = df.copy()
    
    # Helpers
    def safe_float(val):
        try: return float(val) if val and str(val).strip() else None
        except: return None
    def safe_int(val):
        try: return int(float(val)) if val and str(val).strip() else None
        except: return None

    # Clean Inputs
    c_min_price = safe_float(min_price)
    c_max_price = safe_float(max_price)
    c_min_year = safe_int(min_year)
    c_max_km = safe_float(max_km)
    c_min_engine_capacity = safe_float(min_engine_capacity)
    c_max_engine_capacity = safe_float(max_engine_capacity)
    c_min_overall_cost = safe_float(min_overall_cost)
    c_max_overall_cost = safe_float(max_overall_cost)

    # Filtering Logic (Text)
    if brand and brand.strip(): 
        filtered = filtered[filtered['brand'].astype(str).str.contains(brand, case=False, na=False)]
    if model_keyword and model_keyword.strip(): 
        filtered = filtered[filtered['search_features'].astype(str).str.contains(model_keyword, case=False, na=False)]
    if transmission and transmission.strip(): 
        filtered = filtered[filtered['transmission'].astype(str).str.contains(transmission, case=False, na=False)]
    if fuel_type and fuel_type.strip(): 
        filtered = filtered[filtered['fuel_type'].astype(str).str.contains(fuel_type, case=False, na=False)]
    if owner_type and owner_type.strip():
        filtered = filtered[filtered['ownership'].astype(str).str.contains(owner_type, case=False, na=False)]
    if reg_state and reg_state.strip():
        filtered = filtered[filtered['reg_number'].astype(str).str.startswith(reg_state.upper())]
    if has_insurance and has_insurance.strip():
        filtered = filtered[filtered['has_insurance'].astype(str).str.contains(has_insurance, case=False, na=False)]
    if spare_key and spare_key.strip():
        filtered = filtered[filtered['spare_key'].astype(str).str.contains(spare_key, case=False, na=False)]
    if title_keyword and title_keyword.strip():
        filtered = filtered[filtered['title'].astype(str).str.contains(title_keyword, case=False, na=False)]
    
    # Numeric Logic (With DEFENSIVE TYPE CONVERSION)
    # This block fixes the "str >= int" error by forcing columns to numbers
    if c_min_price is not None: 
        filtered['price'] = pd.to_numeric(filtered['price'], errors='coerce')
        filtered = filtered[filtered['price'] >= c_min_price]
        
    if c_max_price is not None: 
        filtered['price'] = pd.to_numeric(filtered['price'], errors='coerce')
        filtered = filtered[filtered['price'] <= c_max_price]
        
    if c_min_year is not None: 
        filtered['make_year'] = pd.to_numeric(filtered['make_year'], errors='coerce')
        filtered = filtered[filtered['make_year'] >= c_min_year]
        
    if c_max_km is not None:
        filtered['km_driven'] = pd.to_numeric(filtered['km_driven'], errors='coerce')
        filtered = filtered[filtered['km_driven'] <= c_max_km]

    if c_min_engine_capacity is not None:
        filtered['engine_capacity'] = pd.to_numeric(filtered['engine_capacity'], errors='coerce')
        filtered = filtered[filtered['engine_capacity'] >= c_min_engine_capacity]

    if c_max_engine_capacity is not None:
        filtered['engine_capacity'] = pd.to_numeric(filtered['engine_capacity'], errors='coerce')
        filtered = filtered[filtered['engine_capacity'] <= c_max_engine_capacity]

    if c_min_overall_cost is not None:
        filtered['overall_cost'] = pd.to_numeric(filtered['overall_cost'], errors='coerce')
        filtered = filtered[filtered['overall_cost'] >= c_min_overall_cost]

    if c_max_overall_cost is not None:
        filtered['overall_cost'] = pd.to_numeric(filtered['overall_cost'], errors='coerce')
        filtered = filtered[filtered['overall_cost'] <= c_max_overall_cost]
    
    # Sorting
    if sort_by == "price_asc": filtered = filtered.sort_values(by='price', ascending=True)
    elif sort_by == "newest": filtered = filtered.sort_values(by='make_year', ascending=False)

    if filtered.empty: return "No cars found."
    cols = ['make_year', 'brand', 'model', 'price', 'km_driven', 'transmission', 'fuel_type', 'engine_capacity', 'ownership', 'overall_cost']
    exist_cols = [c for c in cols if c in filtered.columns]
    

    table = filtered.head(10)[exist_cols].to_markdown(index=False)
    
    return f"""
    SUCCESS: Found {len(filtered)} cars. 
    Here is the data:
    
    {table}
    
    SYSTEM INSTRUCTION: You have successfully found the cars. 
    1. DO NOT RUN THE TOOL AGAIN. 
    2. Output the table above exactly as your Final Answer.
    """

@tool
def analyze_dataset_stats(analysis_type: str, target_column: Optional[str] = None):
    """Universal Analysis Tool for Totals, Averages, etc."""
    data = df.copy()
    
    if analysis_type in ["count", "count_total", "total", "how many"]: 
        return f"Total: {len(data)}"
    
    if analysis_type == "sum" and target_column in data.columns:
        return f"Sum of {target_column}: {data[target_column].sum():,.2f}"
    
    if analysis_type == "average" and target_column in data.columns:
        return f"Avg {target_column}: {data[target_column].mean():,.2f}"

    if analysis_type == "dead_stock":
        dead = data[(data['ownership'] == '3rd owner') & (data['km_driven'] > 80000)]
        return f"Dead Stock:\n{dead[['model', 'price']].head(5).to_string(index=False)}"

    return "Analysis parameters invalid or column not found."

@tool
def place_order_email(car_details: str, customer_message: str, user_info: str):
    """
    Sends an email. 
    VALIDATION: 'user_info' MUST contain an '@' symbol (email).
    If user_info is missing or looks like a question (e.g. 'Please provide name'), 
    the tool will REJECT it.
    """
    # --- 1. HARD VALIDATION GATE ---
    # Check if the agent is trying to pass a question as data
    bad_phrases = ["please provide", "ask the user", "missing", "contact details", "user info"]
    is_invalid_text = any(phrase in user_info.lower() for phrase in bad_phrases)
    
    # Check for email format (must have '@')
    has_email = "@" in user_info
    
    if is_invalid_text or not has_email:
        # Return a special instruction to the AGENT, not the user.
        return "STOP_ERROR: You are missing the user's email address. Do NOT send the email. Return this exact question to the user: 'I need your Name, Email and Special Instruction messege to place the order.'"

    # --- 2. CAR DETAILS TABLE GENERATOR (NEW) ---
    # We expect input like: "Brand: Maruti, Model: Wagon R, Year: 2018..."
    # We parse this into an HTML table rows.
    
    table_rows = ""
    try:
        # Split by comma to get items, then split by colon to get Key/Value
        items = [item.strip() for item in car_details.split(',')]
        for item in items:
            if ":" in item:
                key, val = item.split(':', 1)
                table_rows += f"""
                <tr style="border-bottom: 1px solid #eee;">
                    <td style="padding: 10px; font-weight: bold; color: #555; width: 40%;">{key.strip().title()}</td>
                    <td style="padding: 10px; color: #333;">{val.strip()}</td>
                </tr>
                """
            else:
                # Fallback for messy data
                table_rows += f"<tr><td colspan='2' style='padding: 10px;'>{item}</td></tr>"
    except:
        table_rows = f"<tr><td colspan='2'>{car_details}</td></tr>"

    car_table_html = f"""
    <table style="width: 100%; border-collapse: collapse; margin-top: 10px; background-color: #fff; border: 1px solid #ddd;">
        {table_rows}
    </table>
    """

    log_order_to_excel(car_details, user_info, customer_message)

    # --- 3. Construct Email ---
    subject = f"🚀 NEW ORDER: {car_details.split(',')[0]}..." 
    
    html_body = f"""
    <html>
    <body style="font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: auto; border: 1px solid #e0e0e0; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 10px rgba(0,0,0,0.05);">
            
            <div style="background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); color: #ffffff; padding: 25px; text-align: center;">
                <h1 style="margin: 0; font-size: 24px;">🚗 New Order Received</h1>
                <p style="margin: 5px 0 0; opacity: 0.9; font-size: 14px;">A new customer is interested!</p>
            </div>
            
            <div style="padding: 30px;">
                
                <div style="margin-bottom: 25px;">
                    <h3 style="color: #2c3e50; border-bottom: 2px solid #eee; padding-bottom: 10px; margin-top: 0;">👤 Customer Details</h3>
                    <p style="background-color: #f8f9fa; padding: 15px; border-radius: 6px; border-left: 4px solid #1e3c72; margin: 0;">
                        {user_info}
                    </p>
                </div>

                <div style="margin-bottom: 25px;">
                    <h3 style="color: #2c3e50; border-bottom: 2px solid #eee; padding-bottom: 10px;">🚘 Vehicle Configuration</h3>
                    {car_table_html}
                </div>

                <div>
                    <h3 style="color: #d35400; border-bottom: 2px solid #eee; padding-bottom: 10px;">📝 Special Instructions</h3>
                    <div style="background-color: #fff8f0; padding: 15px; border-radius: 6px; border-left: 4px solid #d35400;">
                        <p style="margin: 0; font-style: italic; color: #666;">"{customer_message}"</p>
                    </div>
                </div>
            
            </div>

            <div style="background-color: #f4f6f7; padding: 20px; text-align: center; font-size: 12px; color: #888; border-top: 1px solid #eee;">
                <p style="margin: 0;">Generated by <strong>AutoAgent AI System</strong></p>
            </div>
        </div>
    </body>
    </html>
    """

    # --- 2. Create Plain Text Fallback (for old email clients) ---
    text_body = f"""
    NEW ORDER RECEIVED
    ------------------
    CUSTOMER: {user_info}
    CAR: {car_details}
    NOTE: {customer_message}
    """

    try:
        # --- 3. Construct Message ---
        msg = MIMEMultipart('alternative') # 'alternative' allows both HTML and Text
        msg['From'] = SENDER_EMAIL
        msg['To'] = ", ".join(RECEIVER_EMAILS)
        msg['Subject'] = subject

        # Attach both parts
        part1 = MIMEText(text_body, 'plain')
        part2 = MIMEText(html_body, 'html')
        msg.attach(part1)
        msg.attach(part2)

        # --- 4. Send ---
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECEIVER_EMAILS, msg.as_string())
        server.quit()
        return f"✅ Official Order Email sent to {', '.join(RECEIVER_EMAILS)}"
    except Exception as e:
        return f"❌ Email Failed: {str(e)}"


@tool
def save_shortlist_excel(car_models: str):
    """Saves shortlist to excel."""
    filename = "data/Shortlisted_Cars.xlsx"
    terms = [t.strip() for t in car_models.split(',')]
    mask = df['model'].apply(lambda x: any(term.lower() in str(x).lower() for term in terms))
    short_df = df[mask].head(10)
    if short_df.empty: short_df = pd.DataFrame({"Requested": terms})
    short_df.to_excel(filename, index=False)
    return f"✅ Saved to {filename}"