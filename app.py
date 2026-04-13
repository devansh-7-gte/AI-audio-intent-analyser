"""
Voice-Controlled Local AI Agent
Main Streamlit Application

A voice-controlled AI agent that processes audio input, classifies intent,
and executes local tools based on user commands.
"""

import streamlit as st
import os
import sys
from pathlib import Path
from datetime import datetime
import json

# Add modules to path
sys.path.insert(0, str(Path(__file__).parent))

from modules.audio_handler import AudioHandler
from modules.stt_engine import STTEngine
from modules.intent_classifier import IntentClassifier
from modules.tool_executor import ToolExecutor
from modules.utils import (
    format_timestamp, format_file_size, get_intent_emoji,
    format_intent_display, get_system_info, validate_audio_file
)

# Page configuration
st.set_page_config(
    page_title="Voice AI Agent",
    page_icon="🎤",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    .status-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
    }
    .error-box {
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
    }
    .info-box {
        background-color: #d1ecf1;
        border-left: 5px solid #17a2b8;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
    }
    .pipeline-step {
        padding: 1rem;
        background-color: #f8f9fa;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #667eea;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if 'stt_engine' not in st.session_state:
        st.session_state.stt_engine = None
    if 'intent_classifier' not in st.session_state:
        st.session_state.intent_classifier = None
    if 'tool_executor' not in st.session_state:
        st.session_state.tool_executor = None
    if 'audio_handler' not in st.session_state:
        st.session_state.audio_handler = AudioHandler()
    if 'processing_complete' not in st.session_state:
        st.session_state.processing_complete = False
    if 'current_result' not in st.session_state:
        st.session_state.current_result = None
    if 'session_history' not in st.session_state:
        st.session_state.session_history = []


def load_models():
    """Load all AI models"""
    try:
        with st.spinner("🔄 Loading Speech-to-Text model..."):
            if st.session_state.stt_engine is None:
                model_size = os.getenv('WHISPER_MODEL_SIZE', 'base')
                st.session_state.stt_engine = STTEngine(model_size=model_size)
        
        with st.spinner("🔄 Initializing Intent Classifier..."):
            if st.session_state.intent_classifier is None:
                ollama_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
                ollama_model = os.getenv('OLLAMA_MODEL', 'llama3.2:latest')
                st.session_state.intent_classifier = IntentClassifier(
                    ollama_url=ollama_url,
                    model=ollama_model
                )
        
        with st.spinner("🔄 Initializing Tool Executor..."):
            if st.session_state.tool_executor is None:
                output_dir = Path(__file__).parent / "output"
                ollama_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
                ollama_model = os.getenv('OLLAMA_MODEL', 'llama3.2:latest')
                st.session_state.tool_executor = ToolExecutor(
                    output_dir=str(output_dir),
                    ollama_url=ollama_url,
                    model=ollama_model
                )
        
        return True
    except Exception as e:
        st.error(f"❌ Error loading models: {str(e)}")
        return False


def process_audio(audio_path):
    """Process audio through the complete pipeline"""
    result = {
        'timestamp': format_timestamp(),
        'audio_path': audio_path,
        'transcription': None,
        'intent': None,
        'execution': None,
        'success': False
    }
    
    # Step 1: Speech-to-Text
    st.markdown("### 🎯 Pipeline Execution")
    
    with st.status("🎤 Step 1: Transcribing audio...", expanded=True) as status:
        try:
            transcription_result = st.session_state.stt_engine.transcribe(audio_path)
            
            if transcription_result['success']:
                result['transcription'] = transcription_result
                st.success(f"✅ Transcription: *{transcription_result['text']}*")
            else:
                st.error(f"❌ Transcription failed: {transcription_result.get('error', 'Unknown error')}")
                return result
        except Exception as e:
            st.error(f"❌ Transcription error: {str(e)}")
            return result
    
    # Step 2: Intent Classification
    with st.status("🧠 Step 2: Classifying intent...", expanded=True) as status:
        try:
            intent_result = st.session_state.intent_classifier.classify_intent(
                transcription_result['text']
            )
            
            if intent_result['success']:
                result['intent'] = intent_result
                
                emoji = get_intent_emoji(intent_result['intent'])
                confidence = intent_result['confidence']
                
                st.success(f"✅ Intent: {emoji} **{intent_result['intent'].upper().replace('_', ' ')}** ({confidence:.0%})")
                st.info(f"💡 {intent_result['explanation']}")
            else:
                st.error("❌ Intent classification failed")
                return result
        except Exception as e:
            st.error(f"❌ Intent classification error: {str(e)}")
            return result
    
    # Step 3: Tool Execution
    with st.status("⚙️ Step 3: Executing action...", expanded=True) as status:
        try:
            execution_result = st.session_state.tool_executor.execute(
                intent_result,
                transcription_result['text']
            )
            
            result['execution'] = execution_result
            
            if execution_result['success']:
                st.success(f"✅ {execution_result['message']}")
                
                # Display output based on action type
                if execution_result.get('output'):
                    if execution_result['action'] in ['write_code', 'summarize', 'general_chat']:
                        st.code(execution_result['output'], language='text')
                    else:
                        st.text(execution_result['output'])
                
                # Display details
                if execution_result.get('details'):
                    with st.expander("📊 Details"):
                        st.json(execution_result['details'])
                
                result['success'] = True
            else:
                st.error(f"❌ {execution_result['message']}")
        except Exception as e:
            st.error(f"❌ Execution error: {str(e)}")
            return result
    
    # Add to session history
    st.session_state.session_history.append(result)
    
    return result


def main():
    """Main application"""
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🎤 Voice-Controlled AI Agent</h1>', unsafe_allow_html=True)
    st.markdown("### Transform your voice into intelligent actions")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Model loading
        if st.button("🔄 Load/Reload Models", use_container_width=True):
            if load_models():
                st.success("✅ All models loaded successfully!")
        
        st.divider()
        
        # System status
        st.header("📊 System Status")
        
        # Check Ollama status
        if st.session_state.intent_classifier:
            status = st.session_state.intent_classifier.check_ollama_status()
            if status['running']:
                st.success("🟢 Ollama: Running")
                with st.expander("Available Models"):
                    for model in status.get('models', []):
                        st.text(f"• {model}")
            else:
                st.error("🔴 Ollama: Not Running")
                st.caption(status.get('error', 'Unknown error'))
        
        # STT Model info
        if st.session_state.stt_engine:
            model_info = st.session_state.stt_engine.get_model_info()
            st.info(f"🎤 STT: {model_info['model']}")
        
        st.divider()
        
        # Session info
        st.header("📈 Session Stats")
        st.metric("Requests Processed", len(st.session_state.session_history))
        
        if st.session_state.tool_executor:
            files = st.session_state.tool_executor.list_output_files()
            st.metric("Files Created", len(files))
        
        st.divider()
        
        # System info
        with st.expander("💻 System Information"):
            sys_info = get_system_info()
            for key, value in sys_info.items():
                st.text(f"{key}: {value}")
    
    # Main content area
    tab1, tab2, tab3 = st.tabs(["🎙️ Voice Input", "📁 Output Files", "📜 History"])
    
    with tab1:
        st.header("Audio Input")
        
        input_method = st.radio(
            "Choose input method:",
            ["Upload Audio File", "Record from Microphone"],
            horizontal=True
        )
        
        audio_path = None
        
        if input_method == "Upload Audio File":
            uploaded_file = st.file_uploader(
                "Upload an audio file",
                type=['wav', 'mp3', 'm4a', 'flac', 'ogg'],
                help="Supported formats: WAV, MP3, M4A, FLAC, OGG"
            )
            
            if uploaded_file:
                # Save uploaded file
                audio_path = st.session_state.audio_handler.save_uploaded_file(uploaded_file)
                
                st.success(f"✅ File uploaded: {uploaded_file.name}")
                
                # Display audio player
                st.audio(uploaded_file, format=f'audio/{uploaded_file.type.split("/")[1]}')
                
                # Get audio info
                audio_info = st.session_state.audio_handler.get_audio_info(audio_path)
                if audio_info:
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Duration", f"{audio_info['duration']:.2f}s")
                    col2.metric("Sample Rate", f"{audio_info['sample_rate']} Hz")
                    col3.metric("Channels", audio_info['channels'])
        
        else:
            st.info("🎤 Microphone recording")
            
            duration = st.slider("Recording duration (seconds)", 3, 10, 5)
            
            if st.button("🔴 Start Recording", use_container_width=True):
                try:
                    with st.spinner(f"Recording for {duration} seconds..."):
                        audio_path = st.session_state.audio_handler.record_audio(duration)
                    
                    st.success("✅ Recording complete!")
                    
                    # Display audio player
                    st.audio(audio_path, format='audio/wav')
                except Exception as e:
                    st.error(f"❌ Recording failed: {str(e)}")
                    st.info("💡 Make sure you have a working microphone and granted permissions.")
        
        # Process button
        st.divider()
        
        if audio_path:
            if st.button("🚀 Process Audio", use_container_width=True, type="primary"):
                # Ensure models are loaded
                if not all([
                    st.session_state.stt_engine,
                    st.session_state.intent_classifier,
                    st.session_state.tool_executor
                ]):
                    st.warning("⚠️ Loading models first...")
                    if not load_models():
                        st.error("❌ Failed to load models. Please check your configuration.")
                        st.stop()
                
                # Process the audio
                result = process_audio(audio_path)
                st.session_state.current_result = result
                st.session_state.processing_complete = True
                
                if result['success']:
                    st.balloons()
        else:
            st.info("👆 Please upload or record audio first")
    
    with tab2:
        st.header("📁 Generated Files")
        
        if st.session_state.tool_executor:
            files = st.session_state.tool_executor.list_output_files()
            
            if files:
                st.success(f"Found {len(files)} file(s) in output directory")
                
                for file_info in files:
                    with st.expander(f"📄 {file_info['name']}"):
                        col1, col2 = st.columns(2)
                        col1.metric("Size", format_file_size(file_info['size']))
                        col2.metric("Modified", file_info['modified'].split('T')[0])
                        
                        # Read and display file content
                        try:
                            with open(file_info['path'], 'r') as f:
                                content = f.read()
                            
                            st.code(content, language='text')
                            
                            # Download button
                            st.download_button(
                                label="⬇️ Download",
                                data=content,
                                file_name=file_info['name'],
                                mime='text/plain'
                            )
                        except Exception as e:
                            st.error(f"Could not read file: {str(e)}")
            else:
                st.info("No files generated yet. Process some audio to create files!")
        else:
            st.warning("Tool executor not initialized. Please load models first.")
    
    with tab3:
        st.header("📜 Session History")
        
        if st.session_state.session_history:
            st.success(f"Total requests: {len(st.session_state.session_history)}")
            
            for idx, entry in enumerate(reversed(st.session_state.session_history)):
                with st.expander(f"Request #{len(st.session_state.session_history) - idx} - {entry['timestamp']}"):
                    # Transcription
                    if entry.get('transcription'):
                        st.markdown("**🎤 Transcription:**")
                        st.info(entry['transcription']['text'])
                    
                    # Intent
                    if entry.get('intent'):
                        st.markdown("**🧠 Intent:**")
                        intent = entry['intent']
                        emoji = get_intent_emoji(intent['intent'])
                        st.success(f"{emoji} {intent['intent'].upper().replace('_', ' ')} ({intent['confidence']:.0%})")
                    
                    # Execution
                    if entry.get('execution'):
                        st.markdown("**⚙️ Execution:**")
                        exec_result = entry['execution']
                        if exec_result['success']:
                            st.success(exec_result['message'])
                            if exec_result.get('output'):
                                st.code(str(exec_result['output'])[:500] + "...", language='text')
                        else:
                            st.error(exec_result['message'])
            
            # Download session data
            st.divider()
            session_json = json.dumps(st.session_state.session_history, indent=2)
            st.download_button(
                label="⬇️ Download Session History",
                data=session_json,
                file_name=f"session_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime='application/json'
            )
        else:
            st.info("No history yet. Start processing audio to build your session history!")
    
    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <p>🤖 Voice-Controlled Local AI Agent | Built with Streamlit & Local AI Models</p>
        <p style='font-size: 0.8rem;'>Supports: File Creation • Code Generation • Text Summarization • General Chat</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()