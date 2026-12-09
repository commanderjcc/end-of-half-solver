# NFL end-of-half game management

Literature supplement, December 8, 2026. See the [main review](../literature-review.md) for the evidence on football transitions and valuation.

The nearest precedents cover different parts of the problem. Boronico and
Newbert put opposing play calls inside dynamic programming. Sackrowitz studies
how the time remaining changes scoring decisions. Lehman, Hahn, Ramanujam and
Alge measure how deadline proximity moderates fourth-down risk taking. Brill,
Yurko and Wyner compare field goals, punts and conversion attempts with a
clock-aware win-probability model and report decision uncertainty. We found no
paper that jointly optimizes both coaches' timeout use, tempo, scrimmage calls
including prevent defense, and kicking through the end of an NFL half.

The comparison target is the solver shipped at the start of this review.
[Scrimmage and clock decisions](../../src/end_of_half/possession.py) use different
decision structures: simultaneous offense–defense calls at the snap and
sequential timeout and tempo choices between snaps. The solver values the end
of the current possession with a [win-probability leaf](../../src/end_of_half/value.py).
The [tournament](../../reports/README.md) compares an empirical coach, a one-snap
coach and a possession solver in the same simulator. A paper can match one
of those design choices while answering a different football question.

## Ranked papers with at least five citations

Relevance comes first: how closely the decision, horizon and objective match
end-of-half coaching. Within comparable scope, the ranking favors a distinct
method, dataset or validation result. Citation count is an inclusion threshold.
Each count links to the OpenAlex work record. **Earlier review** marks work
already covered there. **Abstract** and **metadata** indicate the depth of
verification and limit the claims for those rows.

| Rank | Paper and OpenAlex citations | Contribution and limits |
| ---: | --- | --- |
| 1 | Boronico & Newbert (1999), *Play Calling Strategy in American Football* · [Paper](https://doi.org/10.1123/jsm.13.2.103) · [12](https://openalex.org/W2162345313) | **Abstract.** Embeds a game-theoretic mixed strategy in stochastic dynamic programming for first-and-goal. This is the closest structural match to solving the opposing play calls at each snap. Its objective is touchdown probability in goal-to-go, with no timeout or prevent policy established by the abstract. |
| 2 | Brill, Yurko & Wyner (2025), *Analytics, Have Some Humility* · [Full text](https://arxiv.org/html/2311.03490) · [12](https://openalex.org/W4408424908) | **Earlier review, full text.** Combines fourth-down action outcomes with a win-probability model that sees score, time and both timeout inventories. Bootstraps the differences between action values and recommends a choice when the evidence separates it from the alternatives. A strong benchmark for sensitivity around kick and punt boundaries. Values subsequent states with a fitted model and approximates punt outcomes with a mean next spot. |
| 3 | Sackrowitz (2004), *Dynamic Programming and Time Related Strategies in Sports* · [Chapter](https://doi.org/10.1007/978-3-540-24734-0_3) · [5](https://openalex.org/W110953294) | **Publisher summary and references.** A time-dependent sports DP precedent linked to the author's point-after-touchdown work. The available summary gives the methodological scope. The chapter's exact state, time treatment and recommendations still require full-text verification. |
| 4 | Boronico & Newbert (2001), *An Empirically Driven Mathematical Modelling Analysis for Play Calling Strategy in American Football* · [Paper](https://doi.org/10.1080/16184740108721885) · [9](https://openalex.org/W2018051026) | **Abstract.** Empirical companion to rank 1, based on over 1,700 plays run by Monmouth University over three seasons. It provides a data-backed goal-to-go application of the mixed-strategy recursion. Transfer to NFL teams, clock states and defensive calls requires separate evidence. |
| 5 | Biro & Walker (2022), *A Reinforcement Learning Based Approach to Play Calling in Football* · [Paper](https://doi.org/10.1515/jqas-2021-0029) · [9](https://openalex.org/W3138383275) | **Earlier review, full text.** Uses modified value iteration on a play-by-play MDP with run, pass, punt and field goal. Possession changes use the opponent's scoring utility with a sign change. This is a direct drive-policy comparator. The authors leave clock and score for extensions and simplify kick transitions. |
| 6 | Sackrowitz (2000), *Refining the Point(s)-After-Touchdown Decision* · [Paper](https://doi.org/10.1080/09332480.2000.10542218) · [16](https://openalex.org/W2527004601) | **Earlier review, metadata.** Directly addresses the extra-point versus two-point choice. A specific lead for the solver's try table. The available record does not establish the paper's thresholds or calibration. |
| 7 | Janssen & Daniel (1984), *A Decision Theory Example in Football* · [Paper](https://doi.org/10.1111/j.1540-5915.1984.tb01213.x) · [7](https://openalex.org/W2077657960) | **Abstract.** Derives a maximum-expected-utility rule for kicking versus going for two late in regulation (down 14, Harvard–Cornell 1967) from win/tie/loss utilities and conversion probabilities. An explicit decision-theoretic precedent for the solver's end-of-game try table. |
| 8 | Walker, Risen, Gilovich & Thaler (2018), *Sudden-Death Aversion: Avoiding Superior Options Because They Feel Riskier* · [Paper](https://doi.org/10.1037/pspa0000106) · [18](https://openalex.org/W2783873975) | **Abstract.** Study 1 tabulates how often NFL teams kick the extra point to force overtime rather than go for two to win at the end of regulation, linking conservative try choices to sudden-death aversion. Directly informs comparing an empirical coach against a win-maximizing try policy. |
| 9 | Sahi & Shubik (1988), *A Model of a Sudden-Death Field-Goal Football Game as a Sequential Duel* · [Paper](https://doi.org/10.1016/0165-4896(88)90007-8) · [12](https://openalex.org/W2005451383) | **Metadata and Cowles record.** Models sudden-death field-goal football as a two-player sequential duel, pricing equilibrium kicking and advancement choices. Stylized game mechanics limit direct calibration, but it is the earliest game-theoretic sudden-death model in this literature. |
| 10 | Martin, Timmons & Powell (2017) [8](https://openalex.org/W2761299544) · M. A. Jones (2004) [5](https://openalex.org/W2330860639) · C. Jones (2012) [5](https://openalex.org/W217705479), *Markov-Chain NFL Overtime Analyses* · [2017](https://doi.org/10.3233/jsa-170198) · [2004](https://doi.org/10.1080/07468342.2004.11922094) · [2012](https://doi.org/10.4169/math.mag.85.4.277) | **Earlier review (2017) and abstracts.** Model NFL sudden-death and modified-sudden-death (15-minute and 10-minute) overtime rules as absorbing Markov chains to estimate first-possession win, loss and tie probabilities. Directly price the solver's tie value at 0:00 under NFL rules (Martin et al. was flagged as an abstract-level lead in [penalties-and-identification.md](penalties-and-identification.md)). |
| 11 | Wilson (2020), *College Football Overtime Outcomes: Implications for In-Game Decision-Making* · [Full text](https://doi.org/10.3389/frai.2020.00061) · [5](https://openalex.org/W3080982422) | **Full text, Discussion.** Uses logistic regression and decision trees on Division I-A overtime results. Applies team-specific estimated overtime win probability to the final regulation choice between kicking to tie and trying for two. College overtime rules and team-level predictors limit direct transfer to the NFL. |
| 12 | Romer (2006), *Do Firms Maximize? Evidence from Professional Football* · [Full text](https://eml.berkeley.edu/~dromer/papers/JPE_April06.pdf) · [251](https://openalex.org/W2133269919) | **Earlier review, full text.** Canonical fourth-down DP comparison valuing kicking and going for it in expected points, including field position transferred to the opponent. Groups the 2002 NBER working paper ([26](https://openalex.org/W1982948351)) with the published journal record. Core comparisons use first-quarter situations, while Q2 and Q4 require clock-dependent valuations. |
| 13 | Carter & Machol (1978), *Optimal Strategies on Fourth Down* · [Paper](https://doi.org/10.1287/mnsc.24.16.1758) · [22](https://openalex.org/W2065779043) | **Abstract.** Finds that short-yardage fourth-down field goals are less attractive than conventional coaching practice suggests. An early direct decision study, separate from the authors' 1971 expected-points paper in the earlier review. The abstract leaves exact thresholds and clock treatment open. |
| 14 | Clevenson & Wright (2009), *Go For It: What to Consider When Making Fourth-Down Decisions* · [Paper](https://doi.org/10.1080/09332480.2009.10722945) · [14](https://openalex.org/W1538378694) | **Metadata.** Evaluates fourth-down go-for-it decisions using field position, distance, game state and team conversion rates. Exact model equations and thresholds require full-text inspection. |
| 15 | Yam & Lopez (2019), *What Was Lost? A Causal Estimate of Fourth Down Behavior in the National Football League* · [Paper](https://doi.org/10.3233/JSA-190294) · [41](https://openalex.org/W2953855120) | **Abstract.** Nearest-neighbor matching over 13 NFL seasons compares going for it with kicking on comparable fourth downs. Estimates roughly 0.4 additional wins per team-season for a more aggressive policy in the studied cohort. Pooled effects give limited guidance on field goal versus punt or timeout and coverage choices. |
| 16 | Sackrowitz & Sackrowitz (1996), *Time Management in Sports: Ball Control and Other Myths* · [Paper](https://doi.org/10.1080/09332480.1996.10542484) · [16](https://openalex.org/W2284416733) | **Metadata and citations in later work.** An early ball-control and clock-management lead cited by Beasley et al. for the idea that time management affects both teams' scoring opportunities. Full text was unavailable, so specific tempo or timeout prescriptions remain unverified. |
| 17 | Goldschmied, Nankin & Cafri (2010) [24](https://openalex.org/W2168035106) · Hsu, Liu & Chang (2019) [24](https://openalex.org/W2932257817) · Berry & Wood (2004) [13](https://openalex.org/W2567056602), *Icing the Kicker and Pressure Kicks* · [2010](https://doi.org/10.1123/tsp.24.3.300) · [2019](https://doi.org/10.1371/journal.pone.0214096) · [2004](https://doi.org/10.1080/09332480.2004.10554926) | **Earlier review full text (2019), abstract (2010), metadata (2004).** Berry & Wood introduced the "cold-foot effect"; Goldschmied et al. associated opposing timeouts with lower pressure-kick accuracy; Hsu et al. (2000–2017 NFL data, in [kicking-and-special-teams.md](kicking-and-special-teams.md#field-goal-success-ability-and-decision-effects)) found icing timeouts statistically insignificant overall and even positive in harsher longer-kick conditions, matching Gonzalez Sanchez et al.'s (2024) inconclusive matched result. None prices the opportunity cost of spending the timeout. |
| 18 | McGarrity & Linnen (2010), *Pass or Run: An Empirical Test of the Matching Pennies Game Using Data from the National Football League* · [Paper](https://doi.org/10.4284/sej.2010.76.3.791) · [21](https://openalex.org/W1999414322) | **Abstract.** Tests mixed-strategy Nash equilibrium (matching pennies) when a starting quarterback is injured and replaced by a weaker backup. Finds offenses do not increase run share because defenses counter-adjust against the run, supporting equilibrium randomization over single-agent play optimization. |
| 19 | Yee-Rendón, Rodríguez & Alvarado (2014), *Analysis of Strategies in American Football Using Nash Equilibrium* · [Chapter](https://doi.org/10.1007/978-3-319-10554-3_30) · [14](https://openalex.org/W67280111) | **Metadata and proceedings summary.** Computes normal-form Nash-equilibrium strategy profiles over offensive and defensive role choices parameterized by a context-free grammar and NFL statistics. Uses single-play normal-form payoffs rather than multi-snap end-of-half dynamic state transitions. |
| 20 | Jordan, Melouk & Perry (2009), *Optimizing Football Game Play Calling* · [Paper](https://doi.org/10.2202/1559-0410.1176) · [18](https://openalex.org/W2089765663) | **Earlier review, full text.** Updates a mixed play-calling strategy as information about the defense changes. Its illustrative payoff matrix suggests an opponent-adaptation baseline alongside equilibrium play, without estimating NFL payoffs for prevent or late-half situations. |
| 21 | McGough, Clemons, Ferrara, Norfolk & Young (2010), *A Game-Theoretic Approach to Personnel Decisions in American Football* · [Paper](https://doi.org/10.2202/1559-0410.1255) · [5](https://openalex.org/W1527642312) | **Abstract.** Formulates a game-theoretic model of optimal run/pass play-calling proportions after a passing-personnel improvement, accounting for spillover effects onto rushing productivity. |
| 22 | Porter (1967), *Extra-Point Strategy in Football* · [Paper](https://doi.org/10.1080/00031305.1967.10479847) · [24](https://openalex.org/W2036677649) | **Metadata.** Early try-decision work cited by Sackrowitz (2000). The indexed abstract contains unrelated material, so the paper's model and recommendations remain a full-text retrieval target. |
| 23 | Takayanagi, Takahashi & Sogabe (2022), *AI-Assisted Decision-Making and Risk Evaluation in Uncertain Environment Using Stochastic Inverse Reinforcement Learning* · [Paper](https://doi.org/10.1155/2022/4451427) · [8](https://openalex.org/W4304123848) | **Abstract.** Uses a mixture-density network fitted from 2017 NFL data to generate stochastic transitions, then maximum-entropy inverse RL to infer a reward and derive a policy. Closest AI precedent for learning a coach objective from behavior; does not establish a joint clock, timeout or defense policy. |
| 24 | Urschel & Zhuang (2011), *Are NFL Coaches Risk and Loss Averse?* · [Paper](https://doi.org/10.2202/1559-0410.1311) · [20](https://openalex.org/W2127999969) | **Earlier review, full text.** Uses observations of regular and onside kickoffs and ensuing possession values to infer risk and loss aversion. Direct decision evidence for a related coach action; 2009 kickoff rules and sample limit transfer to today's onside decision. |
| 25 | Rosen & Wilson (2007), *An Analysis of the Defense First Strategy in College Football Overtime Games* · [Paper](https://doi.org/10.2202/1559-0410.1049) · [12](https://openalex.org/W1999124374) | **Abstract.** Studies the decision to start on offense or defense across 328 college overtime games. Only four teams winning the coin toss chose offense first, illustrating thin empirical support for rarely chosen actions under college overtime rules. |
| 26 | Lehman, Hahn, Ramanujam & Alge (2011) [82](https://openalex.org/W2152014626) · Lehman & Hahn (2013) [104](https://openalex.org/W2008572967) · Sobrepere, Keil & Kuusela (2022) [36](https://openalex.org/W4292731357), *Deadline Proximity, Score Gap and Fourth-Down Risk Taking* · [2011](https://doi.org/10.1287/orsc.1100.0626) · [2013](https://doi.org/10.1287/mnsc.1120.1574) · [2022](https://doi.org/10.1177/00018392221117996) | **Abstracts.** Analyze 22,603–23,895 NFL fourth-down decisions, showing how time remaining (deadline proximity), score differential and within/across-period momentum moderate observed fourth-down risk taking. Directly capture clock-dependent empirical coaching behavior without computing an optimal game-theoretic policy. |
| 27 | Goff & Locke (2018 online), *Revisiting Romer* · [Paper](https://doi.org/10.1177/1527002518798686) · [8](https://openalex.org/W2890224933) | **Abstract.** Compares observed fourth-down choices against points and win maximization using 2002–2013 NFL data. Separates decision benchmarks from a model of coaches' risk preferences. |
| 28 | Alamar (2010), *Measuring Risk in NFL Playcalling* · [Paper](https://doi.org/10.2202/1559-0410.1235) · [12](https://openalex.org/W2009337558) | **Abstract.** Compares the risk and mean expected points of run and pass choices using 2005–2008 NFL plays. Finds situations where passing yields higher expected value at lower measured risk; elapsed clock and next-possession value are separate late-game trade-offs. |
| 29 | Laviers, Sukthankar, Aha & Molineaux (2009) [55](https://openalex.org/W1517827948) · Molineaux, Aha & Sukthankar (2009) [20](https://openalex.org/W1599431202) · Laviers & Sukthankar (2011, 2014) [15](https://openalex.org/W113006417) / [7](https://openalex.org/W135342908), *Opponent Modeling and RL in Rush Football* · [AIIDE 2009](https://doi.org/10.1609/aiide.v5i1.12348) · [IJCAI 2011](https://www.ijcai.org/Proceedings/11/Papers/412.pdf) · [2014](https://doi.org/10.1016/b978-0-12-398532-3.00013-0) | **Abstracts.** Recognize defensive plays early in *Rush 2008* to switch offensive plans via opponent modeling, UCT repair and case-based RL (Molineaux et al. 2009). Useful adaptive-opponent precedent, though set inside an arcade simulator with continuous play execution rather than NFL snap-level clock states. |
| 30 | Liu, Durrani, Xuan, Simon & Tan (2024), *Strategy Analysis in NFL Using Probabilistic Reasoning* · [Chapter](https://doi.org/10.1007/978-3-031-69073-0_10) · [10](https://openalex.org/W4402760552) | **Metadata and proceedings summary.** Applies probabilistic model checking to historical NFL drive transitions to evaluate strategy probabilities. Note that OpenAlex's count (10) reflects mainly self-group citations (Semantic Scholar: 2). |
| 31 | Henley & Brown (2016), *Axiomatic Design Applied to Play Calling in American Football* · [Paper](https://doi.org/10.1016/j.procir.2016.08.010) · [6](https://openalex.org/W2529660158) | **Abstract.** Applies axiomatic design decompositions to play calling across 96 simulated games driven by 2015 NFL statistics. Relies on heuristic functional decompositions rather than equilibrium or DP optimization. |
| 32 | Emara, Owens, Smith & Wilmer (2017), *Serial Correlation in National Football League Play Calling and Its Effects on Outcomes* · [Paper](https://doi.org/10.1016/j.socec.2017.01.007) · [13](https://openalex.org/W2247041526) | **Abstract.** Extends Kovash and Levitt's evidence on coaches alternating run and pass. Motivates testing whether an empirical opponent model should see recent calls, without optimizing game management. |
| 33 | Fernandes, Yakubov, Li, Prasad & Chan (2019) [34](https://openalex.org/W2982609264) · Ötting (2021) [20](https://openalex.org/W3013347623) · Heiny & Blevins (2011) [10](https://openalex.org/W1983850476), *Empirical Play-Call Prediction* · [2019](https://doi.org/10.3233/jsa-190348) · [2021](https://doi.org/10.1093/imaman/dpab005) · [2011](https://doi.org/10.2202/1559-0410.1230) | **Full text (2021) and abstracts (2019, 2011).** Predict offensive run/pass tendencies from game state and play sequences using interpretable decision trees/neural nets (Fernandes et al.), hidden Markov models (Ötting, 71.5–71.6% out-of-sample accuracy), and discriminant analysis (Heiny & Blevins), alongside Teich et al. ([7](https://openalex.org/W2229787494)) in the main review. Useful baselines for an empirical opponent model, not optimal controllers. |
| 34 | Reed, Critchfield & Martens (2006) [94](https://openalex.org/W2033851094) · Stilling & Critchfield (2010) [30](https://openalex.org/W2021680451) · Critchfield & Jimenez (2015) [12](https://openalex.org/W2621208269) · Critchfield, Meeks & Stilling (2014) [10](https://openalex.org/W2059585828) · Reed, Skoch & Kaplan (2011) [9](https://openalex.org/W15043423) · Falligant, Boomhower & Pence (2016) [11](https://openalex.org/W2473395658), *Generalized Matching Law in Football Play Selection and PATs* · [2006](https://doi.org/10.1901/jaba.2006.146-05) · [2010](https://doi.org/10.1901/jeab.2010.93-435) · [2016](https://doi.org/10.1016/j.psychsport.2016.07.006) | **Abstracts.** Model aggregate and situation-specific run/pass play calling (plus college PAT/kicker selection in Falligant et al.) via the operant generalized matching law, quantifying turnover-risk and variance biases in observed coaching. Descriptive behavioral models rather than optimal policies. |
| 35 | Slade & Tolhurst (2018), *Job Security and Risk-Taking: Theory and Evidence From Professional Football* · [Paper](https://doi.org/10.1002/soej.12313) · [8](https://openalex.org/W2905467625) | **Abstract.** Directly models and tests how NFL head-coach job security affects fourth-down risk taking, finding a negative relationship. Provides the NFL counterpart to Owens & Roach's college analysis. |
| 36 | Goldner (2017; OpenAlex 2016), *Situational Success: Evaluating Decision-Making in Football* · [6](https://openalex.org/W2788430818) · Quenzel & Shea (2016), *Predicting the Winner of Tied National Football League Games* · [Paper](https://doi.org/10.1177/1527002514539688) · [7](https://openalex.org/W2320101512) | **Abstracts.** Goldner's handbook chapter applies drive-state valuation to fourth-down and late-game choices; Quenzel & Shea study 429 NFL games tied at halftime (1994–2012) and find no statistically significant win-probability advantage from receiving the second-half kickoff, directly testing a key feature in the solver's [win-probability leaf](../../src/end_of_half/value.py). |
| 37 | To, Kilduff, Ordóñez & Schweitzer (2018), *Going for It on Fourth Down: Rivalry Increases Risk Taking, Physiological Arousal, and Promotion Focus* · [Paper](https://doi.org/10.5465/amj.2016.0850) · [107](https://openalex.org/W2752482480) · Schumacher, Keck & Gupta (2025), *Violence and Competition* · [Paper](https://doi.org/10.5465/amj.2023.0306) · [5](https://openalex.org/W4412988649) | **Abstracts.** Use 2000s–2020s NFL fourth-down decisions to study relational and environmental drivers of risky coaching (rivalry and external shocks). Useful only as context on behavioral departures from optimal play. |
| 38 | Roach & Owens (2024), *Updating Beliefs Based on Observed Performance* · [Paper](https://doi.org/10.1177/15270025231222633) · [7](https://openalex.org/W4390613435) | **Abstract.** Finds observed fourth-down decisions respond more strongly to prior failures than successes within a game. A candidate feature for simulating historical coaching behavior; does not establish an optimal response. |
| 39 | Owens & Roach (2018), *Decision-Making on the Hot Seat and the Short List* · [Paper](https://doi.org/10.1016/j.jebo.2018.02.023) · [17](https://openalex.org/W2790859596) | **Abstract.** Estimates firing and promotion risks from pre-season college information and relates them to fourth-down conversion attempts. Suggests job incentives matter for modeling an empirical coach, without producing a late-game policy. |

The [earlier review](yardage-and-decisions.md) also covers
[Goldner's drive model](https://openalex.org/W1997624414) (39 citations),
[Chan et al.'s points-gained model](https://openalex.org/W3124606219) (10),
and [Kovash and Levitt's minimax test](https://openalex.org/W1555113634) (65).
These are supporting value, transition and behavioral studies. For a
win-probability leaf, [Stern](https://doi.org/10.1080/00031305.1991.10475798)
([120](https://openalex.org/W2047377347)),
[Lock & Nettleton](https://openalex.org/W630883101) (68), and
[Pelechrinis's `iWinRNFL`](https://arxiv.org/pdf/1704.00197)
([8](https://openalex.org/W4394643679), an arXiv logistic model using both
teams' timeouts) are historical baselines alongside the solver's leaf.
[Lopez](https://doi.org/10.1515/jqas-2020-0057)
([29](https://openalex.org/W3030604551)) uses tracking data to show that integer
4th-and-1 bucketing causes unmeasured distance confounding (median 0.70 yards to
go when going for it versus 0.98 yards when kicking or punting), and
[Schatz](https://doi.org/10.2202/1559-0410.1010)
([12](https://openalex.org/W2039703951)) outlines early football analytics
problems. For the rubber-band question, [Fry & Shukairy](https://doi.org/10.1515/1559-0410.1362)
([18](https://openalex.org/W1975188192)) match NFL game situations and find little
evidence for improved performance after purported momentum-changing plays, while
[Roebber, Burlingame & deWinter](https://doi.org/10.1371/journal.pone.0269604)
([7](https://openalex.org/W4281737193)) report non-random multi-possession
win-probability streaks even after controlling for fourth-quarter clock
management. Their exclusion or framing makes them complementary to the Side
Quest analysis of large leads. [Dutta et al.](https://doi.org/10.1515/jqas-2019-0052)
([14](https://openalex.org/W3033227804)) offer coverage labels from tracking,
and [Brimberg, Hurley & Johnson](https://doi.org/10.1287/opre.47.3.482)
([7](https://openalex.org/W2098437660)) optimize punt returner positioning.
Related rule-design and puzzle pieces include [Che & Hendershott](https://doi.org/10.1016/j.econlet.2007.10.013)
([25](https://openalex.org/W2046795587)) on auctioning overtime possession and
[Nalebuff](https://doi.org/10.1257/jep.1.2.157)
([45](https://openalex.org/W2137182528)) on two-point conversion puzzles.
Coverage measurement is a prerequisite for estimating a prevent policy's
consequences in comparable situations.

## The closest misses below five citations

- **Beasley, Greenwald & Agha (2015)** directly study offensive timeout use on
  late drives. Their OLS sample includes 83 possessions from the 2009–2011 NFL
  regular seasons, within three points or tied in the final six minutes, all of
  which reached the opponent's 35. Offensive timeout use was associated with
  about 22 additional game-clock seconds to reach that line, and another
  timeout available with about 19 fewer. The effects were concentrated in
  trailing situations. Conditioning on successful arrival excludes failed
  drives, timeouts are chosen in response to game events, and the outcome is
  time to reach a fixed yard line. These estimates cannot prescribe whether to
  spend or save a timeout. [Full text, Method and Table 2](https://oaks.kent.edu/_flysystem/ojs/journals/4/articles/154/submission/154-37-578-1-2-20200103.pdf) · [1 citation](https://openalex.org/W2140648764).
- **Patek & Bertsekas (1998)** solve a 15,250-state offensive-drive MDP exactly,
  then compare approximate and optimistic policy iteration against it. State is
  down, yards to go and yards to goal. Run, pass, field goal and punt feed an
  objective of net points, with the next opponent drive represented by the
  expected points of its starting field position. On this model the exact
  solution took less time than the fastest tested approximation by over an
  order of magnitude. They sketch a clock extension for the final two minutes
  and suggest letting the defense choose plays. This resolves the full-text lead in
  the earlier review. [Author PDF, The Football Model and Discussion](https://web.mit.edu/dimitrib/www/csts.pdf) · [3 citations](https://openalex.org/W1497159557).
- **Williams, Palmquist & Elmore (2022 online)** use NFLSimulatoR to resample
  historical plays by field position, down, distance and action, widening the
  sample when a state-action cell is sparse. They simulate fourth-down and
  run/pass policies over drives. Their introduction identifies timeout usage
  and defensive alignment as further decisions. [Preprint, §§2–3](https://arxiv.org/pdf/2102.01846) · [4 citations](https://openalex.org/W3128980345).
- **Sandholtz et al. (2024)** infer risk preferences for fourth-down choices in
  an empirical MDP. The model averages over time, score and timeout states for
  tractability, so it is especially useful as a contrast to a clock-sensitive
  controller. [Full text](https://arxiv.org/html/2309.00756) · [4 citations](https://openalex.org/W4403925054).
- Other leads include *An Examination on NFL Time Management Efficiency*
  ([1 citation](https://openalex.org/W1488852001), metadata only), Palmquist's
  fourth-down drive simulation ([paper](https://doi.org/10.56902/duurj.2020.2.1.6),
  [2 citations](https://openalex.org/W3118930244), abstract), and the recent
  *Post-Touchdown Decision-Making in American Football*
  ([0 citations](https://openalex.org/W7172335012), metadata only).

- **Shimano, Abe, Iwasaki & Ohkawara (2022)** formulate 1st–3rd down (13
  offensive run/pass choices against 3 defensive formations, parameterized from
  2017 NFL data) as a two-player zero-sum extensive-form game with imperfect
  information and compute approximate Nash equilibria via Counterfactual Regret
  Minimization (CFR). Although unindexed in OpenAlex (and limited to 1st–3rd
  down without field position, score, clock or special teams), it is the closest
  modern game-AI algorithmic precedent to solving simultaneous offense–defense
  mixed play-calling equilibria.
  [AAAI-22 RLG Workshop PDF](https://rlg.mlanctot.info/papers/AAAI22-RLG_paper_23.pdf).
- **Goings (2026)** simulates the kick-or-receive decision under the 2022 NFL
  playoff overtime rule, trading off first possession in a later sudden-death
  phase against the second offense knowing what it needs to score. The
  abstract favors receiving throughout the simulated range. Useful as a
  sensitivity case for the value of a Q4 tie under that rule regime.
  [Paper](https://doi.org/10.1177/22150218261471588) · [0 citations](https://openalex.org/W7169833136).
- **Raymond & Manuel (2026)** use 2017–2023 NFL player data and a nonlinear
  sample-selection correction for fourth-down conversion attempts. The
  abstract reports evidence of selection on unobserved factors. A useful
  follow-up for evaluating how conversion probabilities transfer to new
  policies. [Paper](https://doi.org/10.1177/15270025261490907) · [0 citations](https://openalex.org/W7221066897).

## Practitioner comparisons and the rubber band

**The Side Quest.** Nick Gurol's *Can you find momentum?* is a companion to the
momentum video. Its segment at 2:48 is titled “Pass rate by score margin, and the
rubber band.” It reports Q4 pass rates of 84% when trailing by 9–16, 61% when
tied and 29% when ahead by at least 17, using 206,825 regular-season plays
from 2002–2025. In a separate sample of 34,851 possessions starting in Q3,
teams down at least 17 beat the spread-implied expectation by about three
points from the possession to the final whistle, while teams up at least 17
fell about a point short. These are observational aggregates. The split by
margin mixes team quality, offense, defense and clock incentives. Matching the
aggregate is a check on behavior under historical policies. Comparing prevent
with other calls requires coverage identification and comparable pre-snap
states. [Video companion, rubber-band panel](https://thesidequest.com/posts/momentum-lab/#hb-p3-t).

**Fourth-down tools.** Ben Baldwin's nfl4th makes the same three-way decision
as the fourth-down slice of this solver. Its first-down win-probability model
uses score, field position, clock and both timeout inventories. The current
methods page describes separate conversion rates for desperation situations
and punts valued across a distribution of next-snap locations and special
outcomes, including recoveries and return touchdowns. That makes it an external
benchmark for the three action values. Its learned continuation reflects
historical play and is supplemented by boundary rules including kneel-outs.
The Side Quest's coaching report card and prospect-theory analysis illustrate
what can be learned by comparing observed choices with such a benchmark.
[nfl4th methods](https://www.nfl4th.com/articles/how-nfl4th-works.html) ·
[Coaching Report Card](https://thesidequest.com/posts/coaching-report-card/) ·
[Prospect Theory on Fourth Down](https://thesidequest.com/posts/prospect-theory-on-fourth-down/).

**Textbooks.** Winston's *Mathletics* ([1st ed., 2009/2012](https://doi.org/10.1515/9781400842070),
[60 citations](https://openalex.org/W4254230363); [2nd ed. with Nestler & Pelechrinis, 2022](https://doi.org/10.2307/j.ctv1t8q8wq),
[21 citations](https://openalex.org/W4293227848)) is a widely cited textbook
reference covering fourth-down, two-point and overtime calculations outside the
primary research ranking.

**AI managers across a whole game.** Melville, Mott, Grimsman & Archibald's
*An Extensive Investigation of Strategies in Baseball* is the direct
methodological precedent already credited by the repository. It compares
simulated baseball managers with different planning horizons through a
tournament. Baseball supplies the comparison design. The numbered ranking
covers American football decisions, with the baseball paper kept here as a
cross-sport reference. [Conference paper](https://www.sloansportsconference.com/research-papers/an-extensive-investigation-of-strategies-in-baseball).

## Comparisons this evidence supports

| Decision | Comparison for this solver | What would count as evidence |
| --- | --- | --- |
| Timeout now or save it | Compare controlled timeout choices at the same running-clock dead ball. Vary each team's inventory and whether the next likely possession belongs to the other team. | Report game-clock and scoring effects separately, including drives that never enter field-goal range. Beasley's selected sample can only benchmark the corresponding selected outcome. |
| Field goal, punt or go | Run nfl4th and the solver on matched fourth-down states. Compare their action values and look at disagreements by score, time, kicker range and opponent starting spot. | Show action-value gaps and how often their ordering changes under uncertainty. For a historical comparison, check whether both choices are observed in that part of the state space. |
| Prevent or a different call | Compare the action-conditioned distributions for explosive gains, shorter in-bounds gains, incompletions and elapsed clock. Look at both the historical offensive mix and the offense's best response. | Validate the coverage label independently of the score and clock, then assess outcome support within comparable states. A simulated action ablation measures the value of the modeled option. |
| Run, pass, hurry or drain | Reproduce the Side Quest margin-by-pass-rate and remaining-score summaries using historical or empirical coaching. Then compare policies under shared transition models, including versions with different continuation horizons. | Assess fit under historical behavior and policy differences under simulation as separate results. Divide close-game and large-margin regimes, and report variability across game starts and model fits. |

## Search record

Luna (medium), Gemini 4 Hydrogen (medium) and the initial author ran
overlapping searches in OpenAlex, Crossref and practitioner indexes. A second
audit by Gemini 4 Hydrogen (high) and Claude Opus 5.5 (high) expanded coverage
via OpenAlex single-work endpoints (`/works/W...` and `/autocomplete/works`),
two-hop `referenced_works` / `related_works` snowballing, arXiv, Crossref,
Semantic Scholar and web searches, plus direct inspection of open-access full
texts (arXiv HTML, PLOS ONE XML and the AAAI-22 RLG workshop PDF) and this
repository's companion literature files.

Counts are OpenAlex `cited_by_count` as retrieved on December 8, 2026 UTC.
Working papers and journal versions are grouped, using the published record's
count when available and never summing counts across versions. Public OpenAlex
search/filter daily budget limits and Semantic Scholar rate limits constrained
exhaustive keyword and forward-citation sweeps; older chapters and some
conference or practitioner works have thin indexing. The ranked list is the
verified set found across these passes, with close misses below five citations
or unindexed works retained above for future retrieval.
