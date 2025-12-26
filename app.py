# import streamlit as st
# from utils.config import ST_PAGE_TITLE
# from models.agent_engine import get_agent_executor
# from langchain_community.callbacks import StreamlitCallbackHandler # <--- NEW IMPORT

# # --- UI CONFIG ---
# st.set_page_config(page_title=ST_PAGE_TITLE, page_icon="🏎️")
# st.title(ST_PAGE_TITLE)

# # --- CHAT HISTORY ---
# if "messages" not in st.session_state:
#     st.session_state.messages = [{"role": "assistant", "content": "I am ready. Ask me about inventory, stats, or specific car features!"}]

# for msg in st.session_state.messages:
#     st.chat_message(msg["role"]).write(msg["content"])

# # --- INPUT HANDLING ---
# if prompt := st.chat_input("Ex: Show me cheap SUVs or Analysis of inventory"):
#     st.session_state.messages.append({"role": "user", "content": prompt})
#     st.chat_message("user").write(prompt)

#     # Load Agent
#     agent_executor = get_agent_executor()
    
#     with st.chat_message("assistant"):
#         try:
#             # # Run the Agent
#             # response = agent_executor.invoke(
#             #     {"input": prompt, "chat_history": st.session_state.messages},
#             #     {"callbacks": [st_callback]}
#             # )

#             # # Display Result
#             # st.write(response["output"])
#             # st.session_state.messages.append({"role": "assistant", "content": response["output"]})
#             # --- NEW: SEARCH PROCESS EXPANDER ---
#             with st.expander("View Search Process (Debug)", expanded=False):
#                 # This handler captures the "verbose" output and sends it to this expander
#                 st_callback = StreamlitCallbackHandler(st.container())
                
#                 # Pass the callback here
#                 response = agent_executor.invoke(
#                     {"input": prompt, "chat_history": st.session_state.messages},
#                     {"callbacks": [st_callback]}
#                 )

#             # Display Final Result
#             st.write(response["output"])
#             st.session_state.messages.append({"role": "assistant", "content": response["output"]})


#         except Exception as e:
#             st.error(f"Agent Error: {e}")

import streamlit as st
from langchain_community.callbacks import StreamlitCallbackHandler
from utils.config import ST_PAGE_TITLE
from models.agent_engine import get_agent_executor

# --- UI CONFIG ---
st.set_page_config(page_title=ST_PAGE_TITLE)
st.title(ST_PAGE_TITLE)

# --- CHAT HISTORY ---
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "I am ready. Ask me about inventory, stats, or specific car features!"}]

for msg in st.session_state.messages:
    # If the content is a table string, render as markdown
    if isinstance(msg["content"], str) and "|" in msg["content"] and "-|-" in msg["content"]:
        st.chat_message(msg["role"]).markdown(msg["content"])
    else:
        st.chat_message(msg["role"]).write(msg["content"])

# --- INPUT HANDLING ---
if prompt := st.chat_input("Ex: Show me cheap SUVs"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    agent_executor = get_agent_executor()
    
    with st.chat_message("assistant"):
        try:
            # 1. Run Agent with Debug Container
            with st.expander("🕵️ View Search Process (Debug)", expanded=False):
                st_callback = StreamlitCallbackHandler(st.container())
                response = agent_executor.invoke(
                    {"input": prompt, "chat_history": st.session_state.messages},
                    {"callbacks": [st_callback]}
                )

            # 2. EXTRACT TABLE LOGIC
            # We look at the "intermediate_steps" (the tool history)
            final_content = response["output"]
            tool_outputs = response.get("intermediate_steps", [])
            
            # If the last tool output looks like a table, use THAT as the answer
            if tool_outputs:
                last_tool_output = tool_outputs[-1][1] # Index 1 is the output string
                if isinstance(last_tool_output, str) and "|" in last_tool_output and "-|-" in last_tool_output:
                    final_content = last_tool_output # Override the "This is your final answer" text

            # 3. Render the Result Beautifully
            st.markdown(final_content) # st.markdown renders tables nicely!
            
            # 4. Save to History
            st.session_state.messages.append({"role": "assistant", "content": final_content})

        except Exception as e:
            st.error(f"Agent Error: {e}")