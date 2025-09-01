## Features

### 📱 Real-time Chat
- ✅ **Instant messaging**: Messages appear instantly for all users
- ✅ **Multiple users**: Supports unlimited simultaneous users
- ✅ **Message history**: New users see previous messages when joining
- ✅ **User identification**: Each user has a unique username
- ✅ **Timestamps**: All messages include send time

### 📎 File Sharing
### 📎 File Sharing
- ✅ **Image sharing**: JPG, PNG, GIF, WebP, SVG with instant preview
- ✅ **Video sharing**: MP4, AVI, MOV, WebM, MKV with embedded player
- ✅ **Document sharing**: PDF, DOC, DOCX with download capability
- ✅ **Spreadsheet sharing**: XLS, XLSX, CSV with data table preview
- ✅ **Presentation sharing**: PPT, PPTX files
- ✅ **File persistence**: All files saved on server in organized folders
- ✅ **File size display**: Human-readable file sizes
- ✅ **Download functionality**: Users can download shared files
- ✅ **File type detection**: Automatic file type recognition and handling

### 🔧 Technical Features
- ✅ **Connection management**: Easy connect/disconnect functionality
- ✅ **Responsive design**: Works on desktop and mobile
- ✅ **Error handling**: Graceful handling of connection and file issues
- ✅ **File validation**: Checks for supported file types
- ✅ **Base64 encoding**: Secure file transfer over WebSocket
- ✅ **50MB file limit**: Handles large files efficiently# Real-Time Chat Application with Streamlit and WebSockets

## Requirements

Create a `requirements.txt` file with the following dependencies:

```
streamlit>=1.28.0
websockets>=11.0.3
asyncio
pillow>=10.0.0
pandas>=2.0.0
openpyxl>=3.1.0
python-docx>=0.8.11
PyPDF2>=3.0.0
```

## Installation and Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Save the files**:
   - Save the WebSocket server code as `websocket_server.py`
   - Save the Streamlit app code as `streamlit_app.py`

3. **Run the application**:
   
   **Step 1**: Start the WebSocket server (in terminal 1):
   ```bash
   python websocket_server.py
   ```
   
   **Step 2**: Start the Streamlit app (in terminal 2):
   ```bash
   streamlit run streamlit_app.py
   ```

4. **Access the chat**:
   - Open your browser and go to `http://localhost:8501`
   - To test with 2 people, open the same URL in another browser tab/window or on another device on the same network

## How It Works

### WebSocket Server (`websocket_server.py`)
- Handles multiple client connections simultaneously
- Broadcasts messages to all connected clients in real-time
- Maintains chat history (last 100 messages)
- Includes logging and error handling
- Runs on `ws://localhost:8765`

### Streamlit Frontend (`streamlit_app.py`)
- User-friendly chat interface
- Real-time message display with auto-refresh
- Username-based identification
- Different styling for your messages vs others
- Connection status monitoring
- Message timestamps

## Features

- ✅ **Real-time messaging**: Messages appear instantly for all users
- ✅ **Multiple users**: Supports any number of simultaneous users
- ✅ **Message history**: New users see previous messages when joining
- ✅ **User identification**: Each user has a unique username
- ✅ **Timestamps**: All messages include send time
- ✅ **Connection management**: Easy connect/disconnect functionality
- ✅ **Responsive design**: Works on desktop and mobile
- ✅ **Error handling**: Graceful handling of connection issues

## Usage Tips

1. **File Sharing**: 
   - Use the sidebar file uploader to share files
   - Images and videos display with previews automatically
   - Excel/CSV files show data table previews
   - All users can download shared files
   - Files are organized by username in the uploads folder

2. **Multiple Users**: To test with multiple users, open the Streamlit app in different browser windows or share the URL with others on your network

3. **File Organization**: Files are saved in `uploads/username/timestamp_filename` format

4. **Network Access**: If you want others to access from different computers, modify both files to use `0.0.0.0` instead of `localhost`

5. **File Limits**: 
   - Maximum file size: 50MB
   - Supported formats are validated before upload
   - Files are stored permanently on the server

6. **Performance**: Large files may take time to upload and display depending on connection speed

## Troubleshooting

### Connection Issues
- **Connection Failed**: Make sure the WebSocket server is running first
- **Messages Not Appearing**: Check if the WebSocket server is still running
- **Port Issues**: If port 8765 is busy, change it in both files to another port
- **Firewall**: Make sure your firewall allows connections on port 8765

### File Upload Issues
- **File Not Supported**: Check if the file extension is in the supported list
- **Upload Failed**: Ensure file size is under 50MB
- **Preview Not Working**: Some file types may not preview but can still be downloaded
- **Server Storage**: Check if the server has enough disk space for file storage

### Performance Issues
- **Slow Upload**: Large files take time to process and upload
- **Memory Usage**: Server keeps file data in memory for broadcasts
- **Connection Timeout**: Very large files may timeout during upload

## Customization Options

### File Support
- Add more file types by updating `supported_extensions` in the server
- Modify file size limits by changing `max_size` parameter
- Customize file storage location by changing `uploads_dir`

### UI Customization
- Modify message styling in the Streamlit app
- Change color schemes for different users
- Adjust preview sizes and layouts
- Add custom file type icons

### Server Features
- Implement user authentication
- Add chat rooms/channels
- Enable file encryption
- Add file compression
- Implement file expiry/cleanup

### Advanced Features
- Add emoji reactions to messages and files
- Implement file search functionality
- Add message threading
- Enable file versioning
- Add collaborative editing features

## File Storage Structure

```
uploads/
├── username1/
│   ├── 20241201_143022_image.jpg
│   ├── 20241201_143055_document.pdf
│   └── 20241201_143120_data.xlsx
├── username2/
│   ├── 20241201_144001_video.mp4
│   └── 20241201_144030_presentation.pptx
└── ...
```

Files are organized by username and include timestamp prefixes to ensure uniqueness and chronological ordering.