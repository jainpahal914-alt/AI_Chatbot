
import streamlit as st
import time
import ollama

from chatbot import get_ai_response

from database import (
    init_db,
    create_conversation,
    save_message,
    get_messages,
    get_conversations,
    rename_conversation,
    delete_conversation,
    clear_all_history
)

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Nexus AI",
    page_icon=":material/orbit:",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()

# ==========================================
# PREMIUM USER INTERFACE
# ==========================================

st.html("""
<style>

.stApp {
    background: radial-gradient(
        ellipse at top,
        #21143d 0%,
        #090d19 60%
    );
    color: #f8fafc;
}

/* Hide Streamlit branding */

[data-testid="stAppDeployButton"],
.stDeployButton {
    display: none !important;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

[data-testid="stHeader"] {
    background: transparent;
}

/* Main workspace */

.block-container {
    max-width: 1050px;
    padding-top: 3.5rem !important;
    padding-bottom: 6rem !important;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #111727;
    border-right: 1px solid #302747;
}

[data-testid="stSidebar"] h1 {
    color: #c4b5fd;
    letter-spacing: 3px;
    font-size: 27px;
}

[data-testid="stSidebar"] .stButton button {
    width: 100%;
    justify-content: flex-start;
}

/* Buttons */

.stButton > button {
    background: #151c2e;
    color: #f8fafc;
    border: 1px solid #302747;
    border-radius: 12px;
    min-height: 44px;
    width: 100%;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: #292044;
    border-color: #8b5cf6;
    color: white;
    box-shadow: 0 0 18px #8b5cf625;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(
        120deg, #7c3aed, #6366f1
    );
    border: none;
    color: white;
}

/* Conversation messages */

[data-testid="stChatMessage"] {
    background: #151c2e;
    border: 1px solid #252c40;
    border-radius: 18px;
    padding: 16px;
    margin-bottom: 12px;
}

/* Chat input */

[data-testid="stChatInput"] {
    border: 1px solid #51406f;
    border-radius: 24px;
    box-shadow: 0 0 25px #8b5cf620;
}

/* Popup menu */

[data-testid="stPopover"] button {
    border-radius: 10px;
}

[data-testid="stDownloadButton"] button {
    border-radius: 10px;
}

/* Welcome screen */

.hero {
    text-align: center;
    padding: 10px 10px 20px;
}

.hero h1 {
    font-size: clamp(30px, 5vw, 52px);
    font-weight: 750;
    letter-spacing: -1.5px;
    margin: 10px 0;

    background: linear-gradient(
        90deg,
        #c4b5fd,
        #818cf8,
        #67e8f9
    );

    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero p {
    font-size: 17px;
    color: #94a3b8;
    margin: 8px 0;
}

.top-label {
    color: #a78bfa;
    font-size: 11px;
    letter-spacing: 3px;
    text-align: center;
    margin-bottom: 20px;
}

/* Animated Nexus logo */

.nexus-orb {
    position: relative;
    width: 110px;
    height: 110px;
    margin: 15px auto 25px;
    border-radius: 50%;

    background: radial-gradient(
        circle,
        #a78bfa 0%,
        #7c3aed 18%,
        #312e81 40%,
        transparent 70%
    );

    box-shadow: 0 0 45px #7c3aed50;
    animation: pulse 4s ease-in-out infinite;
}

.nexus-orb::before {
    content: "";
    position: absolute;
    inset: 12px;
    border: 2px solid #67e8f9;
    border-radius: 50%;
    transform: rotate(45deg) scaleY(0.45);
    box-shadow: 0 0 12px #67e8f980;
}

.nexus-orb::after {
    content: "";
    position: absolute;
    inset: 12px;
    border: 2px solid #c4b5fd;
    border-radius: 50%;
    transform: rotate(-45deg) scaleY(0.45);
    box-shadow: 0 0 12px #a78bfa80;
}

@keyframes pulse {

    0%, 100% {
        transform: scale(1);
        opacity: 0.85;
    }

    50% {
        transform: scale(1.08);
        opacity: 1;
    }
}

@media (prefers-reduced-motion: reduce) {
    .nexus-orb {
        animation: none;
    }
}

/* Feature section */

.feature-label {
    text-align: center;
    color: #64748b;
    font-size: 12px;
    letter-spacing: 2px;
    margin: 15px 0;
}

/* Footer */

.nexus-footer {
    text-align: center;
    font-size: 12px;
    color: #94a3b8;
    padding: 15px;
}

</style>
""")

# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "conversation_id": None,
    "temporary_mode": False,
    "temporary_messages": [],
    "last_generation_time": None,
    "selected_prompt": None,
    "generation_error": None
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def reset_chat():

    st.session_state.conversation_id = None
    st.session_state.temporary_messages = []
    st.session_state.last_generation_time = None
    st.session_state.generation_error = None
    st.session_state.selected_prompt = None


def select_prompt(prompt):

    st.session_state.selected_prompt = prompt


def export_messages(messages):

    return "\n\n".join(
        f"{message['role'].upper()}:\n"
        f"{message['content']}"
        for message in messages
    )


@st.cache_data(ttl=15, show_spinner=False)
def check_ollama():

    try:

        client = ollama.Client(
            host="http://127.0.0.1:11434",
            timeout=3.0
        )

        client.list()

        return True

    except Exception:

        return False


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("NEXUS AI")

    st.caption(
        "INTELLIGENCE, REIMAGINED."
    )

    # New conversation

    if st.button(
        "New conversation",
        icon=":material/add:",
        type="primary",
        use_container_width=True
    ):

        reset_chat()

        st.rerun()

    # Temporary conversation

    temporary = st.toggle(
        "Temporary chat",
        value=st.session_state.temporary_mode,
        help="Messages are not saved to SQLite."
    )

    if temporary != st.session_state.temporary_mode:

        st.session_state.temporary_mode = temporary

        reset_chat()

        st.rerun()

    if st.session_state.temporary_mode:

        st.info(
            "Temporary chat is active. "
            "Messages will not be saved "
            "to the conversation database."
        )

    # Search conversations

    search = st.text_input(
        "Search conversations",
        placeholder="Search your chats...",
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("RECENT CONVERSATIONS")

    conversations = get_conversations()

    visible_chats = [
        chat for chat in conversations
        if search.lower() in chat["title"].lower()
    ]

    if not visible_chats:

        st.caption("No conversations found.")

    # Conversation history

    for chat in visible_chats:

        chat_id = chat["id"]
        title = chat["title"]

        col1, col2 = st.columns([5, 1])

        with col1:

            if st.button(
                title,
                key=f"open_{chat_id}",
                use_container_width=True,
                disabled=st.session_state.temporary_mode
            ):

                reset_chat()

                st.session_state.conversation_id = chat_id

                st.rerun()

        with col2:

            with st.popover(
                "⋯",
                use_container_width=True
            ):

                st.caption("CONVERSATION OPTIONS")

                # Rename conversation

                new_title = st.text_input(
                    "Rename conversation",
                    value=title,
                    key=f"title_{chat_id}"
                )

                if st.button(
                    "Rename",
                    icon=":material/edit:",
                    key=f"rename_{chat_id}"
                ):

                    if new_title.strip():

                        rename_conversation(
                            chat_id,
                            new_title.strip()
                        )

                        st.rerun()

                # Export conversation

                chat_messages = get_messages(chat_id)

                st.download_button(
                    "Export conversation",
                    data=export_messages(chat_messages),
                    file_name=f"nexus_chat_{chat_id}.txt",
                    mime="text/plain",
                    key=f"export_{chat_id}"
                )

                st.divider()

                # Delete conversation

                confirm = st.checkbox(
                    "Confirm deletion",
                    key=f"confirm_{chat_id}"
                )

                if st.button(
                    "Delete conversation",
                    icon=":material/delete:",
                    key=f"delete_{chat_id}",
                    disabled=not confirm
                ):

                    delete_conversation(chat_id)

                    if (
                        st.session_state.conversation_id
                        == chat_id
                    ):

                        reset_chat()

                    st.rerun()

    st.divider()

    # ======================================
    # SETTINGS
    # ======================================

    with st.expander("Settings"):

        st.caption("AI MODEL")

        st.write("Llama 3.2 · 1B")

        st.caption("AI ENGINE")

        st.write("Ollama — Local inference")

        st.caption("DATABASE")

        st.write("SQLite")

        st.caption("PRIVACY")

        st.write("Local conversation storage")

        st.caption(
            "Database encryption is not enabled."
        )

        st.divider()

        st.caption("DATA CONTROLS")

        confirm_all = st.checkbox(
            "Confirm deletion of all chats",
            key="confirm_clear_all"
        )

        if st.button(
            "Clear all history",
            icon=":material/delete_forever:",
            disabled=not confirm_all
        ):

            clear_all_history()

            reset_chat()

            st.rerun()

    st.divider()

    # Ollama connectivity

    if check_ollama():

        st.success("Ollama server connected")

    else:

        st.error("Ollama server unavailable")

    st.caption("Nexus AI • Version 4.1")


# ==========================================
# LOAD CONVERSATION
# ==========================================

active_id = st.session_state.conversation_id

if st.session_state.temporary_mode:

    messages = st.session_state.temporary_messages

elif active_id is not None:

    messages = get_messages(active_id)

else:

    messages = []


# ==========================================
# MAIN HEADER
# ==========================================

left, right = st.columns([4, 1])

with left:

    st.markdown("### Nexus Intelligence")

with right:

    st.caption("LLAMA 3.2 · 1B")

if st.session_state.temporary_mode:

    st.caption(
        "Temporary conversation · Not saved to SQLite"
    )


# ==========================================
# PREMIUM WELCOME SCREEN
# ==========================================

if not messages:

    st.html("""
<div class="hero">

    <div class="top-label">
        THE NEXT GENERATION OF INTELLIGENCE
    </div>

    <div class="nexus-orb"></div>

    <h1>Beyond the ordinary.</h1>

    <p>Your ideas. Infinite possibilities.</p>

</div>

<div class="feature-label">
    EXPLORE YOUR POSSIBILITIES
</div>
""")

    # Interactive suggestion buttons

    col1, col2 = st.columns(2)

    with col1:

        st.button(
            "Build & Code",
            icon=":material/code:",
            use_container_width=True,
            on_click=select_prompt,
            args=(
                "Suggest an interesting Python "
                "automation project for beginners.",
            )
        )

        st.button(
            "Explore Ideas",
            icon=":material/lightbulb:",
            use_container_width=True,
            on_click=select_prompt,
            args=(
                "Suggest five innovative "
                "AI project ideas.",
            )
        )

    with col2:

        st.button(
            "Analyze Data",
            icon=":material/analytics:",
            use_container_width=True,
            on_click=select_prompt,
            args=(
                "Explain how AI can help "
                "with business data analysis.",
            )
        )

        st.button(
            "Learn Anything",
            icon=":material/school:",
            use_container_width=True,
            on_click=select_prompt,
            args=(
                "Teach me an interesting "
                "technology concept.",
            )
        )


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

for message in messages:

    avatar = (
        ":material/orbit:"
        if message["role"] == "assistant"
        else ":material/person:"
    )

    with st.chat_message(
        message["role"],
        avatar=avatar
    ):

        st.markdown(message["content"])


# ==========================================
# RESPONSE TIMER
# ==========================================

if st.session_state.last_generation_time is not None:

    st.caption(
        f"Response generated in "
        f"{st.session_state.last_generation_time:.2f}s"
    )


# ==========================================
# ERROR HANDLING
# ==========================================

if st.session_state.generation_error:

    st.error(
        st.session_state.generation_error
    )


# ==========================================
# CHAT INPUT
# ==========================================

user_input = st.chat_input(
    "Ask, create or explore..."
)

prompt = (
    user_input
    or st.session_state.selected_prompt
)

st.session_state.selected_prompt = None


# ==========================================
# AI RESPONSE GENERATION
# ==========================================

if prompt:

    st.session_state.generation_error = None

    st.session_state.last_generation_time = None

    user_message = {
        "role": "user",
        "content": prompt
    }

    # Store user message

    if st.session_state.temporary_mode:

        st.session_state.temporary_messages.append(
            user_message
        )

        messages = st.session_state.temporary_messages

    else:

        if active_id is None:

            active_id = create_conversation(
                prompt[:45]
            )

            st.session_state.conversation_id = active_id

        save_message(
            active_id,
            "user",
            prompt
        )

        messages = get_messages(active_id)

    # Display user message

    with st.chat_message(
        "user",
        avatar=":material/person:"
    ):

        st.markdown(prompt)

    # Generate AI response

    with st.chat_message(
        "assistant",
        avatar=":material/orbit:"
    ):

        try:

            start_time = time.perf_counter()

            response = st.write_stream(
                get_ai_response(messages)
            )

            if (
                not isinstance(response, str)
                or not response.strip()
            ):

                raise RuntimeError(
                    "No response received from Ollama."
                )

            elapsed = (
                time.perf_counter() - start_time
            )

            # Save assistant response

            if st.session_state.temporary_mode:

                st.session_state.temporary_messages.append({
                    "role": "assistant",
                    "content": response
                })

            else:

                save_message(
                    active_id,
                    "assistant",
                    response
                )

            st.session_state.last_generation_time = elapsed

        except Exception as e:

            st.session_state.generation_error = (
                f"Unable to generate response: {e}"
            )

    st.rerun()


# ==========================================
# FOOTER
# ==========================================

st.html("""
<div class="nexus-footer">
    Powered by local intelligence.
    Nexus AI can make mistakes.
    Verify important information.
</div>
""")
