class ConfidenceScorer:
    """Calculates confidence score based on posture and pose metrics."""
    
    # Thresholds for good posture (these can be adjusted via calibration)
    FORWARD_HEAD_GOOD = 45  # Lower is better (less forward lean)
    SHOULDER_SLOUCH_GOOD = 60  # Higher is better (more upright)
    HEAD_TILT_GOOD = 10  # Lower is better (aligned with shoulders)
    
    @staticmethod
    def calculate_confidence_score(metrics_list):
        """
        Calculate confidence score from a list of frame metrics.
        Returns score 0-100 based on if-else rules.
        """
        if not metrics_list or len([m for m in metrics_list if m["detected"]]) == 0:
            return 0.0
        
        # Filter out undetected frames
        detected_metrics = [m for m in metrics_list if m["detected"]]
        
        # Calculate averages
        avg_forward_head = sum(m["forward_head_score"] for m in detected_metrics) / len(detected_metrics)
        avg_shoulder_slouch = sum(m["shoulder_slouch_score"] for m in detected_metrics) / len(detected_metrics)
        avg_head_tilt = sum(m["head_tilt_score"] for m in detected_metrics) / len(detected_metrics)
        
        # Calculate individual scores (0-100)
        forward_head_penalty = max(0, min(100, (avg_forward_head - ConfidenceScorer.FORWARD_HEAD_GOOD) * 2))
        slouch_bonus = max(0, min(100, (avg_shoulder_slouch - ConfidenceScorer.SHOULDER_SLOUCH_GOOD) * 1.5))
        tilt_penalty = max(0, min(100, avg_head_tilt * 5))
        
        # Combined confidence (weighted average)
        confidence = 100 - (forward_head_penalty * 0.3 + tilt_penalty * 0.3 - slouch_bonus * 0.4)
        confidence = max(0, min(100, confidence))
        
        # Individual component scores
        posture_score = 100 - forward_head_penalty
        eye_contact_score = 100 - tilt_penalty  # Head tilt affects eye contact
        head_position_score = slouch_bonus
        
        return {
            "confidence": round(confidence, 1),
            "posture": round(posture_score, 1),
            "eye_contact": round(eye_contact_score, 1),
            "head_position": round(head_position_score, 1),
            "metrics": {
                "avg_forward_head": round(avg_forward_head, 1),
                "avg_shoulder_slouch": round(avg_shoulder_slouch, 1),
                "avg_head_tilt": round(avg_head_tilt, 1)
            }
        }
    
    @staticmethod
    def generate_feedback(confidence_score, posture_score, eye_contact_score, head_position_score):
        """Generate text feedback based on scores."""
        feedback = []
        
        if confidence_score >= 80:
            feedback.append("Excellent presentation confidence! Keep up the great posture.")
        elif confidence_score >= 60:
            feedback.append("Good confidence level. Minor posture adjustments could help.")
        else:
            feedback.append("Focus on improving your posture and head positioning for better confidence.")
        
        if posture_score < 60:
            feedback.append("Try to reduce forward head posture - keep your head back over shoulders.")
        
        if eye_contact_score < 60:
            feedback.append("Reduce head tilt to maintain better eye contact with audience.")
        
        if head_position_score < 60:
            feedback.append("Improve shoulder posture - avoid slouching during presentation.")
        
        return " ".join(feedback)
