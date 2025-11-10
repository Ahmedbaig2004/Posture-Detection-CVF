import cv2
import mediapipe as mp
import numpy as np
import math

mp_pose = mp.solutions.pose
pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

class PoseAnalyzer:
    """Analyzes pose using MediaPipe and calculates metrics."""
    
    @staticmethod
    def calculate_angle(a, b, c):
        """Returns the angle between three points (in degrees)."""
        a = np.array(a)
        b = np.array(b)
        c = np.array(c)
        ba = a - b
        bc = c - b
        cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-6)
        angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))
        return np.degrees(angle)
    
    @staticmethod
    def get_line_angle(p1, p2):
        """Calculates the angle of a line relative to horizontal axis."""
        angle = math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))
        return angle
    
    @staticmethod
    def analyze_frame(frame):
        """Analyze a single frame and extract pose metrics."""
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        metrics = {
            "forward_head_score": 0,
            "shoulder_slouch_score": 0,
            "head_tilt_score": 0,
            "detected": False
        }
        
        try:
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                h, w, _ = image.shape
                
                left_shoulder = [
                    landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x * w,
                    landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y * h
                ]
                right_shoulder = [
                    landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x * w,
                    landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y * h
                ]
                left_ear = [
                    landmarks[mp_pose.PoseLandmark.LEFT_EAR.value].x * w,
                    landmarks[mp_pose.PoseLandmark.LEFT_EAR.value].y * h
                ]
                right_ear = [
                    landmarks[mp_pose.PoseLandmark.RIGHT_EAR.value].x * w,
                    landmarks[mp_pose.PoseLandmark.RIGHT_EAR.value].y * h
                ]
                nose = [
                    landmarks[mp_pose.PoseLandmark.NOSE.value].x * w,
                    landmarks[mp_pose.PoseLandmark.NOSE.value].y * h
                ]
                
                shoulder_mid_point = [
                    (left_shoulder[0] + right_shoulder[0]) / 2,
                    (left_shoulder[1] + right_shoulder[1]) / 2
                ]
                
                # Forward Head Posture
                horizontal_proj = [shoulder_mid_point[0] + 100, shoulder_mid_point[1]]
                forward_head = PoseAnalyzer.calculate_angle(nose, shoulder_mid_point, horizontal_proj)
                
                # Shoulder Slouch
                slouch_angle = PoseAnalyzer.calculate_angle(nose, shoulder_mid_point, left_shoulder)
                
                # Head Tilt
                ear_angle = PoseAnalyzer.get_line_angle(left_ear, right_ear)
                shoulder_angle = PoseAnalyzer.get_line_angle(left_shoulder, right_shoulder)
                head_tilt = abs(ear_angle - shoulder_angle)
                
                metrics["forward_head_score"] = forward_head
                metrics["shoulder_slouch_score"] = slouch_angle
                metrics["head_tilt_score"] = head_tilt
                metrics["detected"] = True
                
                # Draw landmarks on image
                mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
        
        except Exception as e:
            print(f"Error analyzing pose: {e}")
        
        return image, metrics
