"""
Customer Service Agent Application with Voice Notes
"""
import streamlit as st
from datetime import datetime
import database as db
import voice_processor as vp
import translator as tr
from pathlib import Path

# Page config
st.set_page_config(
    page_title="Customer Service Agent - Voice Notes",
    page_icon="🎤",
    layout="wide"
)

# Initialize database
db.init_database()

# Sidebar for model selection
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Model provider selection
    model_provider = st.radio(
        "Translation Model Provider:",
        options=["HuggingFace Cloud", "Ollama Local"],
        index=0,
        help="HuggingFace: Fast cloud models. Ollama: Local models (private, requires Ollama installed)"
    )
    
    use_huggingface = (model_provider == "HuggingFace Cloud")
    
    st.divider()
    
    # Order management
    st.subheader("📦 Order Management")
    
    with st.expander("Create New Order"):
        new_order_id = st.text_input("Order ID", key="new_order")
        new_summary = st.text_area("Summary", key="new_summary")
        
        if st.button("Create Order"):
            if new_order_id:
                db.create_order(new_order_id, new_summary)
                st.success(f"Order {new_order_id} created!")
                st.rerun()
            else:
                st.error("Please enter an Order ID")

# Main content
st.title("🎤 Customer Service Agent - Voice Notes System")
st.caption("Manage orders and add voice notes with multilingual support")

# Get all orders
orders = db.get_all_orders()

if not orders:
    st.info("No orders found. Create a new order using the sidebar.")
else:
    # Display orders table
    st.subheader("📋 Orders")
    
    # Create DataFrame-like display
    col1, col2, col3, col4, col5 = st.columns([1, 1.5, 1.5, 2, 1])
    
    with col1:
        st.write("**Order #**")
    with col2:
        st.write("**Created Date**")
    with col3:
        st.write("**Modified Date**")
    with col4:
        st.write("**Summary**")
    with col5:
        st.write("**Notes**")
    
    st.divider()
    
    # Display each order
    for order in orders:
        col1, col2, col3, col4, col5 = st.columns([1, 1.5, 1.5, 2, 1])
        
        with col1:
            st.write(order['order_id'])
        with col2:
            st.write(order['created_date'][:10] if order['created_date'] else "N/A")
        with col3:
            st.write(order['modified_date'][:10] if order['modified_date'] else "N/A")
        with col4:
            st.write(order['summary'] or "No summary")
        with col5:
            note_count = order.get('note_count', 0)
            if st.button(f"📝 Notes ({note_count})", key=f"notes_{order['order_id']}"):
                st.session_state[f"selected_order_{order['order_id']}"] = True
                st.session_state['selected_order_id'] = order['order_id']
                st.rerun()
    
    st.divider()
    
    # Show note management for selected order
    if 'selected_order_id' in st.session_state:
        order_id = st.session_state['selected_order_id']
        st.subheader(f"📝 Notes for Order: {order_id}")
        
        # Get existing notes
        notes = db.get_notes_for_order(order_id)
        
        if notes:
            st.write("**Note History:**")
            for idx, note in enumerate(notes, 1):
                with st.expander(f"Note #{idx} - {note['created_date'][:19]} ({vp.get_language_name(note['original_language'])})"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**Original Text:**")
                        st.write(note['original_text'])
                        st.caption(f"Language: {vp.get_language_name(note['original_language'])}")
                    
                    with col2:
                        st.write("**English Translation:**")
                        if note['translated_text']:
                            st.write(note['translated_text'])
                        else:
                            st.info("Translation not available")
        
        st.divider()
        
        # Add new note
        st.write("**Add New Note:**")
        
        # Note input method selection
        note_method = st.radio(
            "Choose input method:",
            options=["🎤 Record Voice Note", "⌨️ Type Note"],
            key=f"note_method_{order_id}",
            horizontal=True
        )
        
        if note_method == "🎤 Record Voice Note":
            # Voice recording interface
            if not vp.PYAUDIO_AVAILABLE:
                st.error("❌ PyAudio not available. Please install: `sudo apt-get install portaudio19-dev && pip install pyaudio`")
                st.info("💡 Alternatively, you can use 'Type Note' option or upload an audio file.")
            else:
                col1, col2, col3 = st.columns([1, 1, 1])
                
                with col1:
                    record_duration = st.slider("Recording Duration (seconds)", 3, 30, 10, key=f"duration_{order_id}")
                
                with col2:
                    if st.button("🎙️ Start Recording", key=f"start_record_{order_id}", type="primary"):
                        st.session_state[f"recording_{order_id}"] = True
                        st.session_state[f"recorded_audio_{order_id}"] = None
                        st.session_state[f"transcribed_text_{order_id}"] = None
                
                with col3:
                    if st.button("⏹️ Stop Recording", key=f"stop_record_{order_id}"):
                        if f"recording_{order_id}" in st.session_state and st.session_state[f"recording_{order_id}"]:
                            st.session_state[f"recording_{order_id}"] = False
                
                # Recording status
                if f"recording_{order_id}" in st.session_state and st.session_state[f"recording_{order_id}"]:
                    with st.spinner(f"🎙️ Recording... (up to {record_duration} seconds)"):
                        # Record audio
                        audio_bytes = vp.record_audio(duration=record_duration)
                        
                        if audio_bytes:
                            # Save recorded audio
                            audio_path = vp.save_recorded_audio(audio_bytes, order_id)
                            st.session_state[f"recorded_audio_{order_id}"] = audio_path
                            
                            # Convert speech to text
                            transcribed_text, detected_lang = vp.speech_to_text(audio_path)
                            
                            if transcribed_text:
                                st.session_state[f"transcribed_text_{order_id}"] = transcribed_text
                                st.session_state[f"detected_lang_{order_id}"] = detected_lang
                                st.session_state[f"recording_{order_id}"] = False
                                st.success("✅ Recording completed and transcribed!")
                                st.rerun()
                            else:
                                st.error("❌ Could not transcribe audio. Please try again.")
                                st.session_state[f"recording_{order_id}"] = False
                        else:
                            st.error("❌ Recording failed. Please check your microphone.")
                            st.session_state[f"recording_{order_id}"] = False
                
                # Show transcribed text for confirmation/editing
                if f"transcribed_text_{order_id}" in st.session_state and st.session_state[f"transcribed_text_{order_id}"]:
                    transcribed_text = st.session_state[f"transcribed_text_{order_id}"]
                    detected_lang = st.session_state.get(f"detected_lang_{order_id}", "en")
                    
                    # Detect language from text (more accurate)
                    detected_lang_from_text = vp.detect_language_from_text(transcribed_text)
                    
                    st.write("**Transcribed Text (Please review and edit if needed):**")
                    edited_text = st.text_area(
                        "Edit transcribed text:",
                        value=transcribed_text,
                        height=150,
                        key=f"edited_text_{order_id}"
                    )
                    st.caption(f"Detected Language: {vp.get_language_name(detected_lang_from_text)}")
                    
                    # Translate if not English
                    translated_text = None
                    if detected_lang_from_text != 'en':
                        with st.spinner(f"Translating to English using {model_provider}..."):
                            translated_text = tr.translate_text(
                                edited_text,
                                detected_lang_from_text,
                                target_lang='en',
                                use_huggingface=use_huggingface
                            )
                            
                            if translated_text:
                                st.write("**English Translation:**")
                                st.info(translated_text)
                            else:
                                st.warning("Translation failed. Original text will be saved.")
                    
                    # Save note
                    col_save1, col_save2 = st.columns([1, 1])
                    with col_save1:
                        if st.button("💾 Save Note", key=f"save_recorded_{order_id}", type="primary"):
                            audio_path = st.session_state.get(f"recorded_audio_{order_id}")
                            db.add_note(
                                order_id=order_id,
                                original_text=edited_text,
                                original_language=detected_lang_from_text,
                                translated_text=translated_text,
                                audio_file_path=audio_path
                            )
                            # Clear session state
                            if f"transcribed_text_{order_id}" in st.session_state:
                                del st.session_state[f"transcribed_text_{order_id}"]
                            if f"recorded_audio_{order_id}" in st.session_state:
                                del st.session_state[f"recorded_audio_{order_id}"]
                            if f"detected_lang_{order_id}" in st.session_state:
                                del st.session_state[f"detected_lang_{order_id}"]
                            st.success("✅ Note saved successfully!")
                            st.rerun()
                    
                    with col_save2:
                        if st.button("❌ Cancel", key=f"cancel_recorded_{order_id}"):
                            if f"transcribed_text_{order_id}" in st.session_state:
                                del st.session_state[f"transcribed_text_{order_id}"]
                            if f"recorded_audio_{order_id}" in st.session_state:
                                del st.session_state[f"recorded_audio_{order_id}"]
                            if f"detected_lang_{order_id}" in st.session_state:
                                del st.session_state[f"detected_lang_{order_id}"]
                            st.rerun()
        
        else:
            # Type note interface
            st.write("**Type your note:**")
            typed_text = st.text_area(
                "Enter note text:",
                height=150,
                key=f"typed_text_{order_id}",
                placeholder="Type your note here..."
            )
            
            if typed_text.strip():
                # Detect language
                detected_lang_from_text = vp.detect_language_from_text(typed_text)
                st.caption(f"Detected Language: {vp.get_language_name(detected_lang_from_text)}")
                
                # Translate if not English
                translated_text = None
                if detected_lang_from_text != 'en':
                    with st.spinner(f"Translating to English using {model_provider}..."):
                        translated_text = tr.translate_text(
                            typed_text,
                            detected_lang_from_text,
                            target_lang='en',
                            use_huggingface=use_huggingface
                        )
                        
                        if translated_text:
                            st.write("**English Translation:**")
                            st.info(translated_text)
                        else:
                            st.warning("Translation failed. Original text will be saved.")
                
                # Save note
                if st.button("💾 Save Note", key=f"save_typed_{order_id}", type="primary"):
                    db.add_note(
                        order_id=order_id,
                        original_text=typed_text,
                        original_language=detected_lang_from_text,
                        translated_text=translated_text,
                        audio_file_path=None
                    )
                    st.success("✅ Note saved successfully!")
                    st.rerun()
        
        st.divider()
        
        # Alternative: Upload audio file (legacy option)
        with st.expander("📁 Or upload audio file (alternative)"):
            uploaded_audio = st.file_uploader(
                "Upload Audio File",
                type=['wav', 'mp3', 'm4a', 'ogg', 'flac'],
                key=f"audio_{order_id}"
            )
            
            if uploaded_audio:
                # Process audio
                with st.spinner("Processing audio..."):
                    # Save audio file
                    audio_path = vp.save_uploaded_audio(uploaded_audio, order_id)
                    
                    # Convert speech to text
                    transcribed_text, detected_lang = vp.speech_to_text(audio_path)
                    
                    if transcribed_text:
                        st.success("✅ Audio transcribed successfully!")
                        
                        # Detect language from text (more accurate)
                        detected_lang_from_text = vp.detect_language_from_text(transcribed_text)
                        
                        # Display transcribed text for editing
                        st.write("**Transcribed Text (Please review and edit if needed):**")
                        edited_text = st.text_area(
                            "Edit transcribed text:",
                            value=transcribed_text,
                            height=150,
                            key=f"edited_uploaded_{order_id}"
                        )
                        st.caption(f"Detected Language: {vp.get_language_name(detected_lang_from_text)}")
                        
                        # Translate if not English
                        translated_text = None
                        if detected_lang_from_text != 'en':
                            with st.spinner(f"Translating to English using {model_provider}..."):
                                translated_text = tr.translate_text(
                                    edited_text,
                                    detected_lang_from_text,
                                    target_lang='en',
                                    use_huggingface=use_huggingface
                                )
                                
                                if translated_text:
                                    st.write("**English Translation:**")
                                    st.info(translated_text)
                                else:
                                    st.warning("Translation failed. Original text will be saved.")
                        
                        # Save note
                        if st.button("💾 Save Note", key=f"save_uploaded_{order_id}"):
                            db.add_note(
                                order_id=order_id,
                                original_text=edited_text,
                                original_language=detected_lang_from_text,
                                translated_text=translated_text,
                                audio_file_path=audio_path
                            )
                            st.success("✅ Note saved successfully!")
                            st.rerun()
                    else:
                        st.error("❌ Could not transcribe audio. Please try again or check audio quality.")
        
        # Close button
        if st.button("❌ Close Notes", key=f"close_{order_id}"):
            if f"selected_order_{order_id}" in st.session_state:
                del st.session_state[f"selected_order_{order_id}"]
            if 'selected_order_id' in st.session_state:
                del st.session_state['selected_order_id']
            # Clear any recording state
            for key in list(st.session_state.keys()):
                if key.startswith(f"recording_{order_id}") or key.startswith(f"transcribed_text_{order_id}") or key.startswith(f"recorded_audio_{order_id}") or key.startswith(f"detected_lang_{order_id}"):
                    del st.session_state[key]
            st.rerun()

