import streamlit as st
import cv2
import tempfile
import time
from modules.pose_detector import PoseAnalyzer
from modules.confidence_scorer import ConfidenceScorer
from modules.database import save_session
import pandas as pd

def render_presentation():
    st.title("Start Presentation")
    st.write("Upload a video or use your webcam to analyze your presentation confidence.")
    
    # Input selection
    input_type = st.radio("Select input method:", ["Upload Video", "Use Webcam"])
    
    if input_type == "Upload Video":
        uploaded_file = st.file_uploader("Choose a video file", type=["mp4", "avi", "mov", "mkv"])
        
        if uploaded_file is not None:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_file:
                tmp_file.write(uploaded_file.read())
                video_path = tmp_file.name
            
            if st.button("Analyze Presentation"):
                analyze_video(video_path)
    
    else:  # Webcam
        st.write("Record your presentation using your webcam.")
        
        duration = st.number_input("Recording duration (seconds):", min_value=10, max_value=300, value=30)
        
        if st.button("Start Recording"):
            record_and_analyze(duration)

def analyze_video(video_path):
    """Analyze uploaded or recorded video."""
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    if fps == 0:
        fps = 30
    
    duration_seconds = total_frames / fps if fps > 0 else 0
    
    st.info(f"Analyzing {duration_seconds:.1f} seconds of video...")
    
    # Progress tracking
    progress_bar = st.progress(0)
    metrics_list = []
    frame_count = 0
    
    # Placeholder for video display
    video_placeholder = st.empty()
    metrics_placeholder = st.empty()
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # Resize frame for processing
        frame = cv2.resize(frame, (640, 480))
        
        # Analyze frame
        annotated_frame, metrics = PoseAnalyzer.analyze_frame(frame)
        metrics_list.append(metrics)
        
        # Convert to RGB for display
        annotated_frame_rgb = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
        
        # Update progress
        progress = (frame_count + 1) / total_frames
        progress_bar.progress(progress)
        
        # Display frame
        video_placeholder.image(annotated_frame_rgb, use_column_width=True)
        
        # Display live metrics
        with metrics_placeholder.container():
            col1, col2, col3 = st.columns(3)
            col1.metric("Forward Head", f"{metrics['forward_head_score']:.1f}°")
            col2.metric("Shoulder Slouch", f"{metrics['shoulder_slouch_score']:.1f}°")
            col3.metric("Head Tilt", f"{metrics['head_tilt_score']:.1f}°")
        
        frame_count += 1
        
        # Process every 5th frame to speed up
        if frame_count % 5 != 0:
            continue
    
    cap.release()
    
    # Calculate final scores
    score_result = ConfidenceScorer.calculate_confidence_score(metrics_list)
    confidence = score_result["confidence"]
    posture_score = score_result["posture"]
    eye_contact_score = score_result["eye_contact"]
    head_position_score = score_result["head_position"]
    
    feedback = ConfidenceScorer.generate_feedback(
        confidence, posture_score, eye_contact_score, head_position_score
    )
    
    # Save session
    save_session(
        int(duration_seconds),
        confidence,
        posture_score,
        eye_contact_score,
        head_position_score,
        feedback,
        score_result["metrics"]
    )
    
    # Display results
    st.success("Analysis Complete!")
    display_results(duration_seconds, confidence, posture_score, 
                   eye_contact_score, head_position_score, feedback)

def record_and_analyze(duration):
    """Record from webcam and analyze."""
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        st.error("Could not access webcam")
        return
    
    st.info(f"Recording for {duration} seconds...")
    
    progress_bar = st.progress(0)
    metrics_list = []
    video_placeholder = st.empty()
    metrics_placeholder = st.empty()
    
    start_time = time.time()
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Flip frame for selfie view
        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (640, 480))
        
        # Analyze frame
        annotated_frame, metrics = PoseAnalyzer.analyze_frame(frame)
        metrics_list.append(metrics)
        
        # Convert to RGB for display
        annotated_frame_rgb = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
        
        elapsed = time.time() - start_time
        progress = min(1.0, elapsed / duration)
        progress_bar.progress(progress)
        
        # Display frame
        video_placeholder.image(annotated_frame_rgb, use_column_width=True)
        
        # Display live metrics
        with metrics_placeholder.container():
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Forward Head", f"{metrics['forward_head_score']:.1f}°")
            col2.metric("Shoulder Slouch", f"{metrics['shoulder_slouch_score']:.1f}°")
            col3.metric("Head Tilt", f"{metrics['head_tilt_score']:.1f}°")
            col4.metric("Time", f"{elapsed:.1f}s")
        
        frame_count += 1
        
        if elapsed >= duration:
            break
    
    cap.release()
    
    # Calculate final scores
    score_result = ConfidenceScorer.calculate_confidence_score(metrics_list)
    confidence = score_result["confidence"]
    posture_score = score_result["posture"]
    eye_contact_score = score_result["eye_contact"]
    head_position_score = score_result["head_position"]
    
    feedback = ConfidenceScorer.generate_feedback(
        confidence, posture_score, eye_contact_score, head_position_score
    )
    
    # Save session
    save_session(
        int(elapsed),
        confidence,
        posture_score,
        eye_contact_score,
        head_position_score,
        feedback,
        score_result["metrics"]
    )
    
    st.success("Recording and Analysis Complete!")
    display_results(elapsed, confidence, posture_score, 
                   eye_contact_score, head_position_score, feedback)

def display_results(duration, confidence, posture_score, 
                   eye_contact_score, head_position_score, feedback):
    """Display analysis results."""
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Session Summary")
        st.metric("Session Duration", f"{duration:.1f}s")
        st.metric("Overall Confidence Score", f"{confidence:.1f}/100", delta="Presentation")
    
    with col2:
        st.subheader("Component Scores")
        st.metric("Posture Score", f"{posture_score:.1f}/100")
        st.metric("Eye Contact Score", f"{eye_contact_score:.1f}/100")
        st.metric("Head Position Score", f"{head_position_score:.1f}/100")
    
    st.subheader("Feedback")
    st.info(feedback)
