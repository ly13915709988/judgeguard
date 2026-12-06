"""验证三个新模块：中文偏差基准、轨迹评估、优化闭环。"""

from judgeguard import (
    make_cn_stub_judge,
    CN_BIAS_PAIRS,
    CN_CALIB_SAMPLES,
    CN_SINGLE_SAMPLES,
    build_card,
    render_text,
    Trajectory,
    TrajectoryStep,
    trajectory_report,
    suggest_optimizations,
    route_model,
)


def test_cn_bench():
    judge = make_cn_stub_judge(position_bias=0.6, verbosity_bias=0.4, noise=0.3, seed=7)
    card = build_card(
        judge,
        single_samples=CN_SINGLE_SAMPLES,
        pairs=CN_BIAS_PAIRS,
        calib_samples=CN_CALIB_SAMPLES,
        consistency_repeats=3,
    )
    print("=== 中文偏差基准 ===")
    print(render_text(card))
    return card


def test_trajectory():
    traj = Trajectory(
        task="查天气并设置提醒",
        steps=[
            TrajectoryStep(1, tool="search", args={"q": "天气"}, result="晴", correct=True),
            TrajectoryStep(2, tool="set_reminder", args={"t": "明天"}, result="ok", correct=True),
            TrajectoryStep(3, tool="search", args={"q": "天气"}, result="晴", correct=False),
        ],
        success=True,
        optimal_steps=2,
    )
    r = trajectory_report(traj)
    print("\n=== 轨迹评估 ===")
    print(f"步数={r.n_steps} 效率={r.efficiency} 错误={r.tool_errors} "
          f"正确率={r.step_correctness} 腐坏={r.context_degradation}")


def test_optimize():
    judge = make_cn_stub_judge(position_bias=0.6, verbosity_bias=0.4, noise=0.5, seed=7)
    card = build_card(judge, single_samples=CN_SINGLE_SAMPLES, pairs=CN_BIAS_PAIRS,
                      calib_samples=CN_CALIB_SAMPLES, consistency_repeats=3)
    plan = suggest_optimizations(card)
    print("\n=== 优化闭环 ===")
    print(f"预期提升={plan.expected_trust_gain}")
    for a in plan.actions:
        print(f"  [{a.target}] {a.reason} -> {a.action}")
    print(f"路由: 难度0.2->{route_model(0.2)} 难度0.5->{route_model(0.5)} 难度0.9->{route_model(0.9)}")


if __name__ == "__main__":
    test_cn_bench()
    test_trajectory()
    test_optimize()