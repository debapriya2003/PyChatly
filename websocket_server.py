import asyncio
import websockets
import json
import base64
import os
import mimetypes
from datetime import datetime
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ChatServer:
    def __init__(self):
        self.clients = set()
        self.messages = []
        self.uploads_dir = Path("uploads")
        self.uploads_dir.mkdir(exist_ok=True)

        # Supported file types
        self.supported_extensions = {
            # Images
            '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg',
            # Videos
            '.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv',
            # Documents
            '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.xlsm', '.csv',
            '.ppt', '.pptx', '.txt', '.rtf'
        }

    def is_file_supported(self, filename):
        """Check if file extension is supported"""
        ext = Path(filename).suffix.lower()
        return ext in self.supported_extensions

    def get_file_type(self, filename):
        """Determine file type category"""
        ext = Path(filename).suffix.lower()
        if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg']:
            return 'image'
        elif ext in ['.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv']:
            return 'video'
        elif ext == '.pdf':
            return 'pdf'
        elif ext in ['.xls', '.xlsx', '.xlsm', '.csv']:
            return 'excel'
        elif ext in ['.doc', '.docx']:
            return 'document'
        else:
            return 'file'

    async def save_file(self, file_data, filename, username):
        """Save uploaded file to uploads directory"""
        try:
            # Create user subdirectory
            user_dir = self.uploads_dir / username
            user_dir.mkdir(exist_ok=True)

            # Generate unique filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name, ext = os.path.splitext(filename)
            unique_filename = f"{timestamp}_{name}{ext}"
            file_path = user_dir / unique_filename

            # Decode base64 and save file
            file_bytes = base64.b64decode(file_data)

            with open(file_path, 'wb') as f:
                f.write(file_bytes)

            logger.info(f"File saved: {file_path}")
            return str(file_path), unique_filename

        except Exception as e:
            logger.error(f"Error saving file: {e}")
            return None, None

    async def register(self, websocket):
        """Register a new client"""
        self.clients.add(websocket)
        logger.info(f"Client {websocket.remote_address} connected. Total clients: {len(self.clients)}")

        # Send chat history to new client
        if self.messages:
            for message in self.messages:
                await websocket.send(json.dumps(message))

    async def unregister(self, websocket):
        """Unregister a client"""
        self.clients.discard(websocket)
        logger.info(f"Client {websocket.remote_address} disconnected. Total clients: {len(self.clients)}")

    async def broadcast(self, message, sender_websocket):
        """Broadcast message to all connected clients"""
        if self.clients:
            # Store message in history
            self.messages.append(message)
            # Keep only last 100 messages
            if len(self.messages) > 100:
                self.messages.pop(0)

            # Send to all clients
            disconnected = set()
            for client in self.clients:
                try:
                    await client.send(json.dumps(message))
                except websockets.exceptions.ConnectionClosed:
                    disconnected.add(client)

            # Remove disconnected clients
            for client in disconnected:
                self.clients.discard(client)

    async def handle_message(self, websocket):
        """Handle incoming WebSocket connections and messages"""
        await self.register(websocket)
        try:
            async for message in websocket:
                try:
                    data = json.loads(message)
                    message_type = data.get('type', 'text')

                    if message_type == 'text':
                        # Regular text message
                        chat_message = {
                            'type': 'text',
                            'username': data.get('username', 'Anonymous'),
                            'message': data.get('message', ''),
                            'timestamp': datetime.now().strftime('%H:%M:%S')
                        }

                    elif message_type == 'file':
                        # File upload message
                        username = data.get('username', 'Anonymous')
                        filename = data.get('filename', 'unknown')
                        file_data = data.get('file_data', '')
                        file_size = data.get('file_size', 0)

                        # Check if file is supported
                        if not self.is_file_supported(filename):
                            error_message = {
                                'type': 'error',
                                'message': f'File type not supported: {filename}',
                                'timestamp': datetime.now().strftime('%H:%M:%S')
                            }
                            await websocket.send(json.dumps(error_message))
                            continue

                        # Save file
                        file_path, unique_filename = await self.save_file(file_data, filename, username)

                        if file_path:
                            # Create file message
                            chat_message = {
                                'type': 'file',
                                'username': username,
                                'filename': filename,
                                'unique_filename': unique_filename,
                                'file_path': file_path,
                                'file_type': self.get_file_type(filename),
                                'file_size': file_size,
                                'file_data': file_data,  # Include for immediate display
                                'timestamp': datetime.now().strftime('%H:%M:%S')
                            }
                        else:
                            error_message = {
                                'type': 'error',
                                'message': f'Failed to upload file: {filename}',
                                'timestamp': datetime.now().strftime('%H:%M:%S')
                            }
                            await websocket.send(json.dumps(error_message))
                            continue

                    else:
                        continue  # Unknown message type

                    logger.info(
                        f"Message from {chat_message['username']}: {chat_message.get('message', 'file upload')}")
                    await self.broadcast(chat_message, websocket)

                except json.JSONDecodeError:
                    logger.error("Invalid JSON received")
                except Exception as e:
                    logger.error(f"Error handling message: {e}")
                    error_message = {
                        'type': 'error',
                        'message': f'Server error: {str(e)}',
                        'timestamp': datetime.now().strftime('%H:%M:%S')
                    }
                    try:
                        await websocket.send(json.dumps(error_message))
                    except:
                        pass

        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            await self.unregister(websocket)


# Create chat server instance
chat_server = ChatServer()


async def main():
    """Start the WebSocket server"""
    logger.info("Starting WebSocket server on ws://localhost:8765")
    logger.info("Supported file types:")
    logger.info("- Images: JPG, PNG, GIF, BMP, WebP, SVG")
    logger.info("- Videos: MP4, AVI, MOV, WebM, MKV")
    logger.info("- Documents: PDF, DOC, DOCX, XLS, XLSX, CSV, PPT, PPTX")

    start_server = websockets.serve(
        chat_server.handle_message,
        "localhost",
        8765,
        ping_interval=20,
        ping_timeout=10,
        max_size=50 * 1024 * 1024  # 50MB max message size for file uploads
    )

    await start_server

    logger.info("WebSocket server is running...")
    logger.info("Connect your Streamlit app to ws://localhost:8765")
    logger.info(f"Files will be saved to: {chat_server.uploads_dir.absolute()}")

    # Keep the server running
    await asyncio.Future()  # Run forever


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")