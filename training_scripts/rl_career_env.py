"""
rl_career_env.py
----------------
Reinforcement Learning MDP Environment for AI Career Mentor.
Models a candidate's career-readiness state across 5 dimensions and learns
the optimal sequence of mentorship actions before applying to target roles.
"""

from __future__ import annotations
import numpy as np


class CareerMentorRLEnv:
    """
    Continuous-state, discrete-action RL environment for career mentoring.

    State (5 floats in [0, 1]):
        0: ats_score       (Resume ATS match / 100)
        1: skill_readiness (Role skill alignment / 100)
        2: github_score    (GitHub portfolio strength / 100)
        3: linkedin_score  (LinkedIn profile strength / 100)
        4: interview_prep  (Interview & STAR readiness / 100)

    Actions (Discrete 6):
        0: Optimize Resume & ATS Keywords
        1: Bridge Core Skill Gaps
        2: Build & Document GitHub Portfolio
        3: Optimize LinkedIn Profile & Network
        4: Practice STAR Mock Interviews
        5: Apply to Target Roles (terminal action)
    """

    ACTION_NAMES = [
        "Optimize Resume & ATS Keywords",
        "Bridge Core Skill Gaps",
        "Build & Document GitHub Portfolio",
        "Optimize LinkedIn Profile & Network",
        "Practice STAR Mock Interviews",
        "Apply to Target Roles",
    ]

    WEIGHTS = np.array([0.25, 0.25, 0.15, 0.15, 0.20], dtype=np.float32)

    def __init__(self, max_steps: int = 20, seed: int = 42):
        self.state_dim = 5
        self.action_dim = 6
        self.max_steps = max_steps
        self.rng = np.random.default_rng(seed)
        self.state = np.zeros(self.state_dim, dtype=np.float32)
        self.steps = 0

    def reset(self, initial_state: np.ndarray | None = None) -> np.ndarray:
        """Reset candidate profile to a random starting state (or a given one)."""
        self.steps = 0
        if initial_state is not None:
            self.state = np.clip(np.array(initial_state, dtype=np.float32), 0.0, 1.0)
        else:
            self.state = self.rng.uniform(0.30, 0.85, size=self.state_dim).astype(np.float32)
        return self.state.copy()

    def readiness_score(self, state: np.ndarray | None = None) -> float:
        s = self.state if state is None else state
        return float(np.dot(s, self.WEIGHTS))

    def is_interview_ready(self, state: np.ndarray | None = None) -> bool:
        s = self.state if state is None else state
        overall = self.readiness_score(s)
        return bool(overall >= 0.78 and s[0] >= 0.65 and s[1] >= 0.65 and s[4] >= 0.65)

    def step(self, action: int) -> tuple[np.ndarray, float, bool, dict]:
        """Execute one mentorship action and return (next_state, reward, done, info)."""
        assert 0 <= action < self.action_dim, f"Invalid action: {action}"
        self.steps += 1
        prev_readiness = self.readiness_score()

        # Terminal action: Apply to target roles
        if action == 5:
            ready = self.is_interview_ready()
            overall = self.readiness_score()
            if ready:
                reward = 12.0 + 5.0 * overall
                info = {"outcome": "hired_ready", "readiness": overall, "steps": self.steps}
            else:
                reward = -4.0 - 2.0 * max(0.0, 0.78 - overall)
                info = {"outcome": "rejected_premature", "readiness": overall, "steps": self.steps}
            return self.state.copy(), float(reward), True, info

        # Improvement action (diminishing returns near 1.0)
        noise = float(self.rng.normal(0.0, 0.015))
        s = self.state.copy()

        if action == 0:  # Resume ATS
            s[0] += max(0.02, 0.24 * (1.0 - s[0]) + noise)
        elif action == 1:  # Skill Gap
            s[1] += max(0.02, 0.23 * (1.0 - s[1]) + noise)
            s[4] += max(0.0, 0.05 * (1.0 - s[4]))
        elif action == 2:  # GitHub Portfolio
            s[2] += max(0.02, 0.25 * (1.0 - s[2]) + noise)
            s[1] += max(0.0, 0.04 * (1.0 - s[1]))
        elif action == 3:  # LinkedIn Audit
            s[3] += max(0.02, 0.25 * (1.0 - s[3]) + noise)
        elif action == 4:  # Interview Prep
            s[4] += max(0.02, 0.24 * (1.0 - s[4]) + noise)

        self.state = np.clip(s, 0.0, 1.0)
        new_readiness = self.readiness_score()
        delta = new_readiness - prev_readiness

        # Shaped reward: reward meaningful progress minus per-step time cost
        reward = 5.0 * delta - 0.12
        if self.is_interview_ready():
            reward += 0.25
        done = self.steps >= self.max_steps
        if done:
            # Episode timed out without applying
            reward -= 3.0

        info = {
            "outcome": "timeout" if done else "in_progress",
            "readiness": new_readiness,
            "steps": self.steps,
        }
        return self.state.copy(), float(reward), done, info
