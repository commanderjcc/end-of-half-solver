# What the half solver says about the final two minutes

**Scope.** 2025 regular-season run/dropback states, 2,098 in Q2 and 1,219 in Q4. Each snap gets one vote. Q2 uses estimated win probability at the second-half kickoff. Q4 gives a tie half-credit. Figure paths are relative to the end-of-half-solver checkout.

1. **The model calls Prevent much more often than the NFL labels do.** On comparable scrimmage states, 59.57% vs 3.17% in Q2 and 68.15% vs 5.59% in Q4. In the final 30 seconds of Q4 it is 77.13% vs 21.31%. In Q4, the model's usage drops from 84.28% when the offense is on its own 1–39 to 47.05% inside the opponent's 40.
   - Figure `reports/insights/prevent_usage.png`. Caveat. The detector uses clock, field position and score, and training support is 579 of 69,545 snaps by weight (0.83%), with 14 of 28 matchup cells empty. The solver also picks Prevent first when all defenses tie.

2. **Frequent Prevent, small immediate edge.** The option is worth +0.09 win-probability points in Q2 and +0.16 in Q4 on the current snap. Allowing both teams to use Prevent for the rest of the half is worth +0.15 and +0.35 to the starting defense. In Q4 the whole-half gain is +0.66 when the offense is down 4–8 and −0.32 when it is up 1–3.
   - Figure `reports/insights/prevent_value.png`. Caveat. The whole-half comparison includes each team's chance to defend later. With the Q4 offense down 9+, Prevent was picked 89.59% of the time on matched scrimmage states, but worth 0.1 points on zero of 196 eligible current snaps.

3. **The halftime screen is a low-risk way to keep a drive going.** With 61–90 seconds left in Q2, 26.4% screens in equilibrium vs 3.8% in the NFL labels. At the own 25 against fitted Prevent, screens earn 6.24 yards per call vs 6.41 for short passes, with 2.04% rather than 3.41% turnovers and 30.44% rather than 50.49% incomplete-or-out-of-bounds plays.
   - Figure `reports/insights/offense_mixtures.png`. Caveat. The fitted own-25 screen-versus-Prevent cell rests on 13 weighted training snaps. The detailed play profile illustrates one matchup.

4. **In Q4, start short and go deep when time or the score demands it.** Down 3 at the own 25, 1st-and-10 with timeouts 2–3, short is 100% at 2:00 and 1:30, deep is 100% at 1:00. Down 7 the switch is already visible at 1:30. Deep gets 20+ yards on 16.12% of fitted snaps against Prevent vs 5.59% for short, with 15.38% vs 0.82% sacks. Across Q4 offenses down 9+, deep is 88.0% vs 31.3% in the labels.
   - Figure `reports/insights/offense_mixtures.png`. Caveat. The clock thresholds come from one field position, down and timeout state. The observed share uses soft play labels.

5. **Go for two to force a field-goal tie.** Score a Q4 touchdown from down 5 at 2:00 with two timeouts each. Up 1 before the try, two is worth +8.33 win-probability points over the extra point under `half`, versus −9.41 under `possession`. A conversion puts the scorer up 3.
   - Figure `reports/insights/game_management.png`. Caveat. The model values a regulation tie at 0.5 and uses fitted special-teams rates.

6. **Playing the next possession changes clock and kickoff calls.** Up 3 with 0:30 left, 2nd-and-6 at midfield and two timeouts each, `half` saves the defense's timeout and lets the offense drain. `possession` calls the timeout. Down 3 at kickoff with 1:00 left and three timeouts each, onside is +1.17 win-probability points versus a standard kick under `half`, versus −1.59 under `possession`.
   - Figure `reports/insights/game_management.png`. Caveat. These are selected states, conditional on the 2025 kickoff rules and fitted clock and recovery probabilities.
