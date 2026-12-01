class RecommendationEngine:
    def __init__(self):
        pass

    def get_recommendation(self, score, mastery, speed_label, behavior_cluster):
        
        # Plain statements about the estimate, nothing more. This used to
        # promise "simpler resources" had been unlocked (nothing is unlocked)
        # and remark on a learning style that, without the clustering model,
        # is "General Learner" for everyone.
        decision = {
            "action": "Keep going",
            "message": "You are making progress. Look over the questions you missed, then take the next quiz.",
            "next_difficulty": "medium"
        }

        if mastery < 0.4:
            decision["action"] = "Worth revising"
            decision["message"] = ("Your estimate for this topic is still low. Read the lesson notes and the "
                                   "questions you missed before your next quiz.")
            decision["next_difficulty"] = "easy"
        elif mastery > 0.8:
            decision["action"] = "Strong"
            decision["message"] = "Your estimate for this topic is high. Keep practising to confirm it holds."
            decision["next_difficulty"] = "hard"

        return decision

recommender = RecommendationEngine()
