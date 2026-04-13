# 🎤 Voice-Controlled Local AI Agent

A powerful voice-controlled AI agent that processes audio input, classifies user intent, and executes local tools autonomously. Built with local AI models for privacy and offline capability.

## 📋 Table of Contents

- [Features](#features)
- [System Architecture](#system-architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
- [Supported Intents](#supported-intents)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Demo](#demo)
- [Technical Article](#technical-article)

## ✨ Features

- 🎙️ **Dual Audio Input**: Record from microphone or upload audio files
- 🗣️ **Speech-to-Text**: Local Whisper model for accurate transcription
- 🧠 **Intent Classification**: LLM-powered intent detection via Ollama
- ⚙️ **Tool Execution**: Automated actions based on classified intent
- 📊 **Beautiful UI**: Clean Streamlit interface with real-time feedback
- 🔒 **Safety First**: All file operations restricted to `output/` directory
- 📈 **Session Tracking**: Complete history of all processed requests
- 🎯 **4 Core Intents**: File creation, code generation, summarization, general chat

## 🏗️ System Architecture

```
┌─────────────────┐
│  Audio Input    │  (Microphone / File Upload)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Speech-to-Text  │  (Whisper Model)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Intent Classify │  (Ollama LLM)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Tool Execution  │  (Python Actions)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  UI Display     │  (Streamlit)
└─────────────────┘
```

### Component Breakdown

1. **Audio Handler**: Manages microphone recording and file uploads
2. **STT Engine**: Converts audio to text using HuggingFace Whisper
3. **Intent Classifier**: Analyzes text and determines user intent using local LLM
4. **Tool Executor**: Executes appropriate actions (create files, generate code, etc.)
5. **Streamlit UI**: Displays the entire pipeline with beautiful visualizations

## 📦 Prerequisites

### Required Software

- **Python 3.8+** ([Download](https://www.python.org/downloads/))
- **Ollama** ([Download](https://ollama.ai/download))
- **Git** (for cloning the repository)

### System Requirements

- **Minimum**: 8GB RAM, CPU-only mode supported
- **Recommended**: 16GB RAM, NVIDIA GPU with CUDA support
- **Disk Space**: ~5GB for models

## 🚀 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/voice-ai-agent.git
cd voice-ai-agent
```

### Step 2: Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Install and Configure Ollama

```bash
# Download and install Ollama from https://ollama.ai/download

# Pull the LLM model (choose one):
ollama pull llama3.2:latest    # Recommended (4.7GB)
# OR
ollama pull phi3:latest         # Smaller alternative (2.2GB)
# OR
ollama pull mistral:latest      # Another good option (4.1GB)

# Verify Ollama is running:
ollama list
```

### Step 4: Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your preferred settings
# Default values should work for most users
```

### Step 5: Create Output Directory

```bash
# Create the output directory for safe file operations
mkdir -p output
```

## 🎮 Usage

### Starting the Application

```bash
# Make sure your virtual environment is activated
# Make sure Ollama is running (check with: ollama list)

# Run the Streamlit app
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Using the Application

#### Option 1: Upload Audio File

1. Click on "Upload Audio File" tab
2. Upload a `.wav`, `.mp3`, or other supported audio file
3. Click "🚀 Process Audio"
4. View the results in real-time

#### Option 2: Record from Microphone

1. Click on "Record from Microphone" tab
2. Select recording duration (3-10 seconds)
3. Click "🔴 Start Recording"
4. Speak your command clearly
5. Click "🚀 Process Audio"
6. View the results in real-time

### Example Commands

Try these voice commands:

- **File Creation**: "Create a new file called notes.txt"
- **Code Generation**: "Write a Python function to calculate fibonacci numbers"
- **Summarization**: "Summarize the following text: [your text]"
- **General Chat**: "What is machine learning?"

## 🎯 Supported Intents

| Intent | Description | Example Commands |
|--------|-------------|------------------|
| **create_file** | Create new files or folders | "Create a file called todo.txt"<br>"Make a new document" |
| **write_code** | Generate and save code | "Write a Python retry function"<br>"Create a JavaScript calculator" |
| **summarize** | Summarize text content | "Summarize this paragraph"<br>"Give me a TLDR" |
| **general_chat** | Answer questions, chat | "What is AI?"<br>"Explain quantum computing" |

## 📁 Project Structure

```
voice-ai-agent/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── README.md                  # This file
│
├── modules/                   # Core modules
│   ├── __init__.py
│   ├── audio_handler.py       # Audio input/recording
│   ├── stt_engine.py          # Speech-to-Text engine
│   ├── intent_classifier.py   # Intent classification
│   ├── tool_executor.py       # Action execution
│   └── utils.py               # Helper functions
│
├── output/                    # Safe directory for generated files
│   └── .gitkeep
│
└── assets/                    # Static assets (if any)
    └── .gitkeep
```

## ⚙️ Configuration

### Environment Variables

Edit `.env` file to customize:

```bash
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:latest

# Whisper Model Size (tiny, base, small, medium, large)
WHISPER_MODEL_SIZE=base
```

### Model Size Comparison

| Model | Size | Speed | Accuracy | RAM Required |
|-------|------|-------|----------|--------------|
| tiny | 39M | Fastest | Good | 1GB |
| base | 74M | Fast | Better | 1GB |
| small | 244M | Medium | Very Good | 2GB |
| medium | 769M | Slow | Excellent | 5GB |
| large | 1550M | Slowest | Best | 10GB |

**Recommendation**: Start with `base` for balanced performance.

## 🔧 Troubleshooting

### Common Issues

#### 1. "Cannot connect to Ollama"

**Solution**:
```bash
# Check if Ollama is running
ollama list

# If not running, start it:
ollama serve

# Pull required model if missing:
ollama pull llama3.2:latest
```

#### 2. "CUDA out of memory" or slow transcription

**Solution**: Use smaller Whisper model
```bash
# In .env file, change:
WHISPER_MODEL_SIZE=tiny  # or base instead of small/medium
```

#### 3. "No module named 'sounddevice'"

**Solution**:
```bash
pip install --upgrade -r requirements.txt
```

#### 4. Microphone not working

**Solution**:
- Check system permissions for microphone access
- Test with: `python -c "import sounddevice as sd; print(sd.query_devices())"`
- Try uploading an audio file instead

#### 5. "Rate limit exceeded" or slow responses

**Solution**:
- Ollama might be overloaded
- Restart Ollama: Kill the process and run `ollama serve`
- Use a smaller model: `ollama pull phi3:latest`

### Hardware Workarounds

#### Low RAM Systems (< 8GB)

1. Use smallest models:
   ```bash
   # In .env:
   WHISPER_MODEL_SIZE=tiny
   OLLAMA_MODEL=phi3:latest
   ```

2. Close other applications while running

#### No GPU Available

The system works perfectly on CPU! It will be slower but functional:
- Whisper base model: ~10-15 seconds per audio
- LLM inference: ~5-10 seconds per request

**Note**: This is documented as acceptable per assignment requirements.

## 🎥 Demo

[Watch the demo video](YOUR_YOUTUBE_LINK_HERE)

The demo shows:
1. File creation via voice command
2. Code generation and saving
3. Text summarization
4. General chat interaction

## 📝 Technical Article

Read the full technical article explaining the architecture, challenges, and solutions:

[Link to Article](YOUR_ARTICLE_LINK_HERE)

Topics covered:
- Why we chose each technology
- Model selection rationale
- Challenges faced and solutions
- Performance benchmarks
- Future improvements

## 🎁 Bonus Features Implemented

- ✅ **Human-in-the-Loop**: UI shows complete pipeline before execution
- ✅ **Graceful Degradation**: Comprehensive error handling throughout
- ✅ **Memory**: Complete session history with downloadable logs
- ✅ **Model Info**: Real-time system status and model information

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for Whisper model
- Ollama team for local LLM infrastructure
- HuggingFace for model hosting
- Streamlit for the amazing UI framework

## 📧 Contact

For questions or feedback:
- GitHub Issues: [Create an issue](https://github.com/yourusername/voice-ai-agent/issues)
- Email: your.email@example.com

---

**Built with ❤️ for the Mem0 AI/ML Developer Intern Assignment**