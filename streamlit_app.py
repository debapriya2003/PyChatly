import streamlit as st
import asyncio
import websockets
import json
import threading
import time
import base64
import queue
from datetime import datetime
import io
from PIL import Image
import pandas as pd

# Configure Streamlit page
st.set_page_config(
    page_title="Real-Time Chat with File Sharing",
    page_icon="💬",
    layout="wide"
)


class ChatClient:
    def __init__(self):
        self.websocket = None
        self.message_queue = queue.Queue()
        self.is_connected = False
        self.connection_thread = None

    async def connect_websocket(self, username):
        """Connect to WebSocket server"""
        try:
            self.websocket = await websockets.connect(
                "ws://localhost:8765",
                max_size=50 * 1024 * 1024  # 50MB max message size
            )
            self.is_connected = True
            st.session_state.connection_status = "Connected"

            # Listen for messages
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    self.message_queue.put(data)
                except json.JSONDecodeError:
                    continue

        except Exception as e:
            self.is_connected = False
            st.session_state.connection_status = f"Connection failed: {str(e)}"

    def start_connection(self, username):
        """Start WebSocket connection in a separate thread"""

        def run_connection():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.connect_websocket(username))

        self.connection_thread = threading.Thread(target=run_connection, daemon=True)
        self.connection_thread.start()

    async def send_message(self, username, message):
        """Send text message to WebSocket server"""
        if self.websocket and self.is_connected:
            try:
                data = {
                    'type': 'text',
                    'username': username,
                    'message': message
                }
                await self.websocket.send(json.dumps(data))
                return True
            except Exception as e:
                st.error(f"Failed to send message: {e}")
                self.is_connected = False
                return False
        return False

    async def send_file(self, username, uploaded_file):
        """Send file to WebSocket server"""
        if self.websocket and self.is_connected:
            try:
                # Read file data and encode to base64
                file_data = uploaded_file.read()
                file_data_b64 = base64.b64encode(file_data).decode('utf-8')

                data = {
                    'type': 'file',
                    'username': username,
                    'filename': uploaded_file.name,
                    'file_data': file_data_b64,
                    'file_size': len(file_data)
                }

                await self.websocket.send(json.dumps(data))
                return True
            except Exception as e:
                st.error(f"Failed to send file: {e}")
                self.is_connected = False
                return False
        return False

    def get_new_messages(self):
        """Get new messages from the queue"""
        messages = []
        while not self.message_queue.empty():
            try:
                messages.append(self.message_queue.get_nowait())
            except queue.Empty:
                break
        return messages


def format_file_size(size_bytes):
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0B"
    size_names = ["B", "KB", "MB", "GB"]
    import math
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s} {size_names[i]}"


def display_file_message(msg, is_own_message):
    """Display file message with appropriate preview"""
    username = msg.get('username', 'Unknown')
    filename = msg.get('filename', 'Unknown file')
    file_type = msg.get('file_type', 'file')
    file_size = msg.get('file_size', 0)
    timestamp = msg.get('timestamp', '')
    file_data = msg.get('file_data', '')

    # Color scheme based on message owner
    if is_own_message:
        bg_color = "#007bff"
        text_color = "white"
        align = "right"
        user_label = "You"
    else:
        bg_color = "#f1f3f4"
        text_color = "black"
        align = "left"
        user_label = username

    # File info
    file_info = f"📎 {filename} ({format_file_size(file_size)})"

    try:
        if file_type == 'image' and file_data:
            # Display image preview
            image_data = base64.b64decode(file_data)
            image = Image.open(io.BytesIO(image_data))

            st.markdown(f"""
            <div style='text-align: {align}; margin: 10px 0;'>
                <div style='display: inline-block; background-color: {bg_color}; color: {text_color}; 
                            padding: 8px 12px; border-radius: 15px; max-width: 70%;'>
                    <strong>{user_label}:</strong> {file_info}
                </div>
                <div style='font-size: 0.8em; color: #666; margin-top: 2px;'>
                    {timestamp}
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Display image
            if align == "right":
                col1, col2 = st.columns([1, 2])
                with col2:
                    st.image(image, caption=filename, width=300)
            else:
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.image(image, caption=filename, width=300)

        elif file_type == 'video' and file_data:
            # Display video
            st.markdown(f"""
            <div style='text-align: {align}; margin: 10px 0;'>
                <div style='display: inline-block; background-color: {bg_color}; color: {text_color}; 
                            padding: 8px 12px; border-radius: 15px; max-width: 70%;'>
                    <strong>{user_label}:</strong> {file_info}
                </div>
                <div style='font-size: 0.8em; color: #666; margin-top: 2px;'>
                    {timestamp}
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Display video
            video_data = base64.b64decode(file_data)
            if align == "right":
                col1, col2 = st.columns([1, 2])
                with col2:
                    st.video(video_data)
            else:
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.video(video_data)

        elif file_type == 'excel' and file_data:
            # Display Excel preview
            st.markdown(f"""
            <div style='text-align: {align}; margin: 10px 0;'>
                <div style='display: inline-block; background-color: {bg_color}; color: {text_color}; 
                            padding: 8px 12px; border-radius: 15px; max-width: 70%;'>
                    <strong>{user_label}:</strong> {file_info}
                </div>
                <div style='font-size: 0.8em; color: #666; margin-top: 2px;'>
                    {timestamp}
                </div>
            </div>
            """, unsafe_allow_html=True)

            try:
                excel_data = base64.b64decode(file_data)
                if filename.lower().endswith('.csv'):
                    df = pd.read_csv(io.BytesIO(excel_data))
                else:
                    df = pd.read_excel(io.BytesIO(excel_data))

                if align == "right":
                    col1, col2 = st.columns([1, 2])
                    with col2:
                        st.write(f"**{filename} Preview:**")
                        st.dataframe(df.head(10), use_container_width=True)
                        if len(df) > 10:
                            st.caption(f"Showing first 10 of {len(df)} rows")
                else:
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.write(f"**{filename} Preview:**")
                        st.dataframe(df.head(10), use_container_width=True)
                        if len(df) > 10:
                            st.caption(f"Showing first 10 of {len(df)} rows")
            except Exception as e:
                st.error(f"Could not preview {filename}: {str(e)}")

        else:
            # Generic file display
            st.markdown(f"""
            <div style='text-align: {align}; margin: 10px 0;'>
                <div style='display: inline-block; background-color: {bg_color}; color: {text_color}; 
                            padding: 8px 12px; border-radius: 15px; max-width: 70%;'>
                    <strong>{user_label}:</strong> {file_info}
                </div>
                <div style='font-size: 0.8em; color: #666; margin-top: 2px;'>
                    {timestamp}
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Provide download button
            if file_data:
                file_bytes = base64.b64decode(file_data)
                st.download_button(
                    label=f"Download {filename}",
                    data=file_bytes,
                    file_name=filename,
                    key=f"download_{timestamp}_{filename}"
                )

    except Exception as e:
        st.error(f"Error displaying file {filename}: {str(e)}")


# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'username' not in st.session_state:
    st.session_state.username = ""
if 'chat_client' not in st.session_state:
    st.session_state.chat_client = ChatClient()
if 'connection_status' not in st.session_state:
    st.session_state.connection_status = "Not connected"
if 'connected' not in st.session_state:
    st.session_state.connected = False

# Main app layout
st.title("💬 Real-Time Chat with File Sharing")

# Sidebar for connection and file upload
with st.sidebar:
    st.header("Connection")

    # Username input
    username = st.text_input(
        "Enter your username:",
        value=st.session_state.username,
        placeholder="Your name here..."
    )

    # Connection button
    if not st.session_state.connected:
        if st.button("Connect to Chat", type="primary"):
            if username.strip():
                st.session_state.username = username.strip()
                st.session_state.chat_client.start_connection(username.strip())
                st.session_state.connected = True
                time.sleep(1)  # Give connection time to establish
                st.rerun()
            else:
                st.error("Please enter a username")
    else:
        st.success(f"Connected as: **{st.session_state.username}**")
        if st.button("Disconnect"):
            st.session_state.connected = False
            st.session_state.chat_client = ChatClient()
            st.session_state.connection_status = "Disconnected"
            st.rerun()

    # Connection status
    st.write(f"Status: {st.session_state.connection_status}")

    if st.session_state.connected:
        st.markdown("---")
        st.header("📎 File Sharing")

        # File uploader
        uploaded_file = st.file_uploader(
            "Share a file",
            type=['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'svg',
                  'mp4', 'avi', 'mov', 'wmv', 'webm', 'mkv',
                  'pdf', 'doc', 'docx', 'xls', 'xlsx', 'csv',
                  'ppt', 'pptx', 'txt'],
            help="Supported: Images, Videos, PDFs, Excel files, Documents"
        )

        if uploaded_file is not None:
            st.write(f"**File:** {uploaded_file.name}")
            st.write(f"**Size:** {format_file_size(uploaded_file.size)}")

            if st.button("Send File", type="primary"):
                with st.spinner("Uploading file..."):
                    # Send file using asyncio
                    async def send_file():
                        success = await st.session_state.chat_client.send_file(
                            st.session_state.username,
                            uploaded_file
                        )
                        return success


                    # Run the async function
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    success = loop.run_until_complete(send_file())

                    if success:
                        st.success("File sent successfully!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Failed to send file. Please check your connection.")

        st.markdown("---")
        st.markdown("""
        **Supported Files:**
        - 🖼️ Images: JPG, PNG, GIF, WebP, SVG
        - 🎥 Videos: MP4, AVI, MOV, WebM
        - 📄 PDFs and Documents
        - 📊 Excel: XLS, XLSX, CSV
        - 📝 PowerPoint: PPT, PPTX
        """)

# Main chat interface
if st.session_state.connected:
    # Get new messages
    new_messages = st.session_state.chat_client.get_new_messages()
    if new_messages:
        st.session_state.messages.extend(new_messages)
        st.rerun()

    # Chat display area
    st.subheader("Chat Messages")

    # Create a container for messages
    message_container = st.container()

    with message_container:
        if st.session_state.messages:
            for msg in st.session_state.messages[-50:]:  # Show last 50 messages
                msg_type = msg.get('type', 'text')
                username = msg.get('username', 'Unknown')
                timestamp = msg.get('timestamp', '')
                is_own_message = username == st.session_state.username

                if msg_type == 'text':
                    # Regular text message
                    message = msg.get('message', '')

                    if is_own_message:
                        st.markdown(f"""
                        <div style='text-align: right; margin: 10px 0;'>
                            <div style='display: inline-block; background-color: #007bff; color: white; 
                                        padding: 8px 12px; border-radius: 15px; max-width: 70%;'>
                                <strong>You:</strong> {message}
                            </div>
                            <div style='font-size: 0.8em; color: #666; margin-top: 2px;'>
                                {timestamp}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style='text-align: left; margin: 10px 0;'>
                            <div style='display: inline-block; background-color: #f1f3f4; color: black; 
                                        padding: 8px 12px; border-radius: 15px; max-width: 70%;'>
                                <strong>{username}:</strong> {message}
                            </div>
                            <div style='font-size: 0.8em; color: #666; margin-top: 2px;'>
                                {timestamp}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                elif msg_type == 'file':
                    # File message
                    display_file_message(msg, is_own_message)

                elif msg_type == 'error':
                    # Error message
                    error_msg = msg.get('message', 'Unknown error')
                    st.error(f"⚠️ {error_msg}")
        else:
            st.info("No messages yet. Start the conversation or share a file!")

    # Message input
    st.subheader("Send Message")

    # Create a form for message input
    with st.form("message_form", clear_on_submit=True):
        col1, col2 = st.columns([4, 1])

        with col1:
            message_input = st.text_input(
                "Type your message:",
                placeholder="Type your message here...",
                label_visibility="collapsed"
            )

        with col2:
            send_button = st.form_submit_button("Send", type="primary", use_container_width=True)

    # Handle message sending
    if send_button and message_input.strip():
        # Send message using asyncio
        async def send_msg():
            success = await st.session_state.chat_client.send_message(
                st.session_state.username,
                message_input.strip()
            )
            return success


        # Run the async function
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        success = loop.run_until_complete(send_msg())

        if not success:
            st.error("Failed to send message. Please check your connection.")

    # Auto-refresh to get new messages
    if st.session_state.connected:
        time.sleep(0.1)  # Small delay to prevent excessive refreshing
        st.rerun()

else:
    # Show connection instructions
    st.info("👈 Please enter your username and connect to start chatting!")

    st.markdown("""
    ### Enhanced Chat App Features:

    #### 📱 **Real-time Chat**
    - Instant messaging between users
    - Message history and timestamps
    - User identification

    #### 📎 **File Sharing**
    - **Images**: JPG, PNG, GIF, WebP, SVG with instant preview
    - **Videos**: MP4, AVI, MOV, WebM with embedded player
    - **Documents**: PDF, DOC, DOCX with download option
    - **Spreadsheets**: XLS, XLSX, CSV with data preview
    - **Presentations**: PPT, PPTX files

    #### 🚀 **How to Use:**
    1. **Start the WebSocket server**: Run `websocket_server.py`
    2. **Enter your username** and connect
    3. **Send messages** using the text input
    4. **Share files** using the sidebar file uploader
    5. **View shared content** directly in the chat

    #### 💡 **Tips:**
    - Images and videos display with previews
    - Excel/CSV files show data tables
    - All files can be downloaded by other users
    - Maximum file size: 50MB
    - Files are saved on the server for persistence
    """)

# Footer
st.markdown("---")
st.markdown("*Enhanced Chat App with File Sharing - Built with Streamlit and WebSockets*")