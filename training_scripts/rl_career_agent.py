"""
rl_career_agent.py
------------------
Pure-NumPy Deep Q-Network (DQN) with Experience Replay and Target Network
for the CareerMentorRLEnv environment.
Trains, evaluates, and saves policy weights + JSON summary.
"""

from __future__ import annotations
import json
import os
import time
from collections import deque
import numpy as np

from rl_career_env import CareerMentorRLEnv


class NumpyDQN:
    """2-hidden-layer MLP Q-network trained with Adam optimizer in pure NumPy."""

    def __init__(self, state_dim: int, action_dim: int, hidden_dim: int = 64, lr: float = 2e-3, seed: int = 42):
        rng = np.random.default_rng(seed)
        self.lr = lr
        self.t = 0

        def he_init(din: int, dout: int) -> np.ndarray:
            return (rng.standard_normal((din, dout)) * np.sqrt(2.0 / din)).astype(np.float32)

        self.params = {
            "W1": he_init(state_dim, hidden_dim),
            "b1": np.zeros(hidden_dim, dtype=np.float32),
            "W2": he_init(hidden_dim, hidden_dim),
            "b2": np.zeros(hidden_dim, dtype=np.float32),
            "W3": he_init(hidden_dim, action_dim),
            "b3": np.zeros(action_dim, dtype=np.float32),
        }
        self.m = {k: np.zeros_like(v) for k, v in self.params.items()}
        self.v = {k: np.zeros_like(v) for k, v in self.params.items()}

    def copy_from(self, other: "NumpyDQN") -> None:
        for k, val in other.params.items():
            self.params[k] = val.copy()

    def forward(self, x: np.ndarray) -> tuple[np.ndarray, dict]:
        z1 = x @ self.params["W1"] + self.params["b1"]
        a1 = np.maximum(0.0, z1)
        z2 = a1 @ self.params["W2"] + self.params["b2"]
        a2 = np.maximum(0.0, z2)
        q = a2 @ self.params["W3"] + self.params["b3"]
        cache = {"x": x, "z1": z1, "a1": a1, "z2": z2, "a2": a2, "q": q}
        return q, cache

    def predict(self, state: np.ndarray) -> np.ndarray:
        x = state[None, :] if state.ndim == 1 else state
        q, _ = self.forward(x)
        return q[0] if state.ndim == 1 else q

    def train_step(self, states: np.ndarray, actions: np.ndarray, targets: np.ndarray) -> float:
        batch_size = states.shape[0]
        q_pred, cache = self.forward(states)

        q_selected = q_pred[np.arange(batch_size), actions]
        td_error = q_selected - targets
        loss = float(np.mean(0.5 * (td_error ** 2)))

        # Backprop
        dq = np.zeros_like(q_pred)
        dq[np.arange(batch_size), actions] = np.clip(td_error, -2.0, 2.0) / batch_size

        grads = {}
        grads["W3"] = cache["a2"].T @ dq
        grads["b3"] = np.sum(dq, axis=0)

        da2 = dq @ self.params["W3"].T
        dz2 = da2 * (cache["z2"] > 0)
        grads["W2"] = cache["a1"].T @ dz2
        grads["b2"] = np.sum(dz2, axis=0)

        da1 = dz2 @ self.params["W2"].T
        dz1 = da1 * (cache["z1"] > 0)
        grads["W1"] = cache["x"].T @ dz1
        grads["b1"] = np.sum(dz1, axis=0)

        # Adam update
        self.t += 1
        beta1, beta2, eps = 0.9, 0.999, 1e-8
        for k, g in grads.items():
            g = np.clip(g, -5.0, 5.0)
            self.m[k] = beta1 * self.m[k] + (1.0 - beta1) * g
            self.v[k] = beta2 * self.v[k] + (1.0 - beta2) * (g ** 2)
            m_hat = self.m[k] / (1.0 - beta1 ** self.t)
            v_hat = self.v[k] / (1.0 - beta2 ** self.t)
            self.params[k] -= self.lr * m_hat / (np.sqrt(v_hat) + eps)

        return loss

    def save(self, path: str) -> None:
        np.savez(path, **self.params)

    def load(self, path: str) -> None:
        data = np.load(path)
        for k in self.params:
            self.params[k] = data[k]


def train_agent(
    episodes: int = 1600,
    batch_size: int = 64,
    gamma: float = 0.96,
    seed: int = 42,
    save_dir: str = ".",
) -> dict:
    env = CareerMentorRLEnv(max_steps=20, seed=seed)
    online_net = NumpyDQN(env.state_dim, env.action_dim, hidden_dim=64, lr=2e-3, seed=seed)
    target_net = NumpyDQN(env.state_dim, env.action_dim, hidden_dim=64, lr=2e-3, seed=seed)
    target_net.copy_from(online_net)

    replay = deque(maxlen=15000)
    rng = np.random.default_rng(seed)

    eps_start, eps_end, eps_decay_episodes = 1.0, 0.05, int(episodes * 0.75)
    episode_rewards = []
    episode_outcomes = []
    losses = []

    t0 = time.time()
    for ep in range(1, episodes + 1):
        eps = max(eps_end, eps_start - (eps_start - eps_end) * (ep / eps_decay_episodes))
        state = env.reset()
        ep_reward = 0.0
        done = False
        info = {}

        while not done:
            if rng.random() < eps:
                action = int(rng.integers(0, env.action_dim))
            else:
                q_vals = online_net.predict(state)
                action = int(np.argmax(q_vals))

            next_state, reward, done, info = env.step(action)
            replay.append((state, action, reward, next_state, float(done)))
            state = next_state
            ep_reward += reward

            if len(replay) >= batch_size:
                idx = rng.choice(len(replay), size=batch_size, replace=False)
                batch = [replay[i] for i in idx]
                s_b = np.array([b[0] for b in batch], dtype=np.float32)
                a_b = np.array([b[1] for b in batch], dtype=np.int64)
                r_b = np.array([b[2] for b in batch], dtype=np.float32)
                ns_b = np.array([b[3] for b in batch], dtype=np.float32)
                d_b = np.array([b[4] for b in batch], dtype=np.float32)

                # Double DQN target
                next_actions = np.argmax(online_net.predict(ns_b), axis=1)
                next_q_target = target_net.predict(ns_b)[np.arange(batch_size), next_actions]
                targets = r_b + gamma * next_q_target * (1.0 - d_b)
                losses.append(online_net.train_step(s_b, a_b, targets))

        if ep % 15 == 0:
            target_net.copy_from(online_net)

        episode_rewards.append(ep_reward)
        episode_outcomes.append(info.get("outcome", "unknown"))

        if ep % 200 == 0 or ep == episodes:
            recent_r = float(np.mean(episode_rewards[-200:]))
            recent_succ = sum(1 for o in episode_outcomes[-200:] if o == "hired_ready") / min(200, len(episode_outcomes))
            avg_loss = float(np.mean(losses[-200:])) if losses else 0.0
            print(
                f"[Episode {ep:4d}/{episodes}] eps={eps:.2f} | "
                f"avg_reward={recent_r:6.2f} | ready_apply_rate={recent_succ*100:5.1f}% | loss={avg_loss:.4f}",
                flush=True,
            )

    train_time = round(time.time() - t0, 2)

    os.makedirs(save_dir, exist_ok=True)
    policy_path = os.path.join(save_dir, "rl_career_policy.npz")
    online_net.save(policy_path)

    # Evaluate trained policy over 100 unseen test episodes
    eval_env = CareerMentorRLEnv(max_steps=20, seed=999)
    eval_rewards = []
    eval_steps = []
    eval_successes = 0
    eval_final_readiness = []

    for _ in range(100):
        s = eval_env.reset()
        done = False
        tot_r = 0.0
        info = {}
        while not done:
            a = int(np.argmax(online_net.predict(s)))
            s, r, done, info = eval_env.step(a)
            tot_r += r
        eval_rewards.append(tot_r)
        eval_steps.append(info.get("steps", 15))
        eval_final_readiness.append(info.get("readiness", 0.0))
        if info.get("outcome") == "hired_ready":
            eval_successes += 1

    # Sample scenario walkthroughs
    scenarios = [
        ("Fresher (Weak ATS & Skills)", [0.30, 0.28, 0.45, 0.50, 0.35]),
        ("Experienced Dev (Weak GitHub & LinkedIn)", [0.80, 0.82, 0.30, 0.32, 0.72]),
        ("Already Interview Ready", [0.85, 0.84, 0.80, 0.78, 0.82]),
    ]
    walkthroughs = []
    for label, init_vec in scenarios:
        s = eval_env.reset(np.array(init_vec, dtype=np.float32))
        actions_taken = []
        done = False
        tot_r = 0.0
        while not done:
            a = int(np.argmax(online_net.predict(s)))
            actions_taken.append(CareerMentorRLEnv.ACTION_NAMES[a])
            s, r, done, info = eval_env.step(a)
            tot_r += r
        walkthroughs.append({
            "scenario": label,
            "initial_readiness": round(eval_env.readiness_score(np.array(init_vec, dtype=np.float32)) * 100, 1),
            "final_readiness": round(info.get("readiness", 0.0) * 100, 1),
            "steps": info.get("steps", 0),
            "outcome": info.get("outcome"),
            "total_reward": round(tot_r, 2),
            "action_plan": actions_taken,
        })

    summary = {
        "episodes_trained": episodes,
        "training_seconds": train_time,
        "eval_episodes": 100,
        "eval_success_rate_pct": round(eval_successes, 1),
        "eval_avg_reward": round(float(np.mean(eval_rewards)), 2),
        "eval_avg_steps": round(float(np.mean(eval_steps)), 2),
        "eval_avg_final_readiness_pct": round(float(np.mean(eval_final_readiness)) * 100, 1),
        "walkthroughs": walkthroughs,
    }

    results_path = os.path.join(save_dir, "rl_training_results.json")
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\n=== EVALUATION SUMMARY (100 TEST EPISODES) ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)
    return summary


if __name__ == "__main__":
    train_agent()
