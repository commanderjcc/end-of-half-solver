# NFL end-of-half game management

Literature supplement, December 8, 2026. See the [main review](../literature-review.md) for the evidence on football transitions and valuation.

The nearest precedents cover different parts of the problem. Boronico and
Newbert put opposing play calls inside dynamic programming. Sackrowitz studies
how the time remaining changes scoring decisions. Brill, Yurko and Wyner
compare field goals, punts and conversion attempts with a clock-aware
win-probability model and report decision uncertainty. We found no paper that
jointly optimizes both coaches' timeout use, tempo, scrimmage calls including
prevent defense, and kicking through the end of an NFL half.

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
| 7 | Wilson (2020), *College Football Overtime Outcomes: Implications for In-Game Decision-Making* · [Full text](https://doi.org/10.3389/frai.2020.00061) · [5](https://openalex.org/W3080982422) | **Full text, Discussion.** Uses logistic regression and decision trees on Division I-A overtime results. Applies team-specific estimated overtime win probability to the final regulation choice between kicking to tie and trying for two. A useful comparison for the solver's value of a tie at 0:00. College overtime rules and team-level predictors limit direct transfer to the NFL. |
| 8 | Romer (2006), *Do Firms Maximize? Evidence from Professional Football* · [Full text](https://eml.berkeley.edu/~dromer/papers/JPE_April06.pdf) · [251](https://openalex.org/W2133269919) | **Earlier review, full text.** The canonical fourth-down DP comparison values kicking and going for it in expected points, including field position transferred to the opponent. Its core decision comparisons use first-quarter situations. This makes it an expected-points benchmark for kicks and punts with ample time, while Q2 and Q4 require their own clock-dependent valuations. |
| 9 | Carter & Machol (1978), *Optimal Strategies on Fourth Down* · [Paper](https://doi.org/10.1287/mnsc.24.16.1758) · [22](https://openalex.org/W2065779043) | **Abstract.** Finds that short-yardage fourth-down field goals are less attractive than conventional coaching practice suggests. An early direct decision study, separate from the authors' 1971 expected-points paper in the earlier review. The abstract supplies the direction of the finding and leaves the exact threshold and clock treatment open. |
| 10 | Yam & Lopez (2019), *What Was Lost? A Causal Estimate of Fourth Down Behavior in the National Football League* · [Paper](https://doi.org/10.3233/JSA-190294) · [41](https://openalex.org/W2953855120) | **Abstract.** Nearest-neighbor matching over 13 NFL seasons compares going for it with kicking on comparable fourth downs. Estimates roughly 0.4 additional wins per team-season for a more aggressive policy in the studied cohort. Useful as an empirical check within overlap. A pooled effect gives limited guidance on field goal versus punt or timeout and coverage choices. |
| 11 | Sackrowitz & Sackrowitz (1996), *Time Management in Sports: Ball Control and Other Myths* · [Paper](https://doi.org/10.1080/09332480.1996.10542484) · [16](https://openalex.org/W2284416733) | **Metadata and citations in later work.** An early ball-control and clock-management lead cited by Beasley et al. for the idea that time management affects both teams' scoring opportunities. Full text was unavailable, so specific tempo or timeout prescriptions remain unverified. |
| 12 | Goldschmied, Nankin & Cafri (2010), *Pressure Kicks in the NFL* · [Paper](https://doi.org/10.1123/tsp.24.3.300) · [24](https://openalex.org/W2168035106) | **Abstract.** A mixed-effects model associates timeouts called by the defending team with lower pressure-kick accuracy. The [later matched NFL analysis](kicking-and-special-teams.md#field-goal-success-ability-and-decision-effects) reports an inconclusive estimate, including in its final-two-minute subgroup. Neither estimate measures the opportunity cost of spending that timeout. |
| 13 | Jordan, Melouk & Perry (2009), *Optimizing Football Game Play Calling* · [Paper](https://doi.org/10.2202/1559-0410.1176) · [18](https://openalex.org/W2089765663) | **Earlier review, full text.** Updates a mixed play-calling strategy as information about the defense changes. Its illustrative payoff matrix suggests an opponent-adaptation baseline alongside equilibrium play. The illustration does not estimate NFL payoffs for prevent or late-half situations. |
| 14 | Porter (1967), *Extra-Point Strategy in Football* · [Paper](https://doi.org/10.1080/00031305.1967.10479847) · [24](https://openalex.org/W2036677649) | **Metadata.** Early try-decision work cited by Sackrowitz (2000). The indexed abstract appears to contain unrelated material, so the paper's model and recommendations remain a full-text retrieval target. |
| 15 | Takayanagi, Takahashi & Sogabe (2022), *AI-Assisted Decision-Making and Risk Evaluation in Uncertain Environment Using Stochastic Inverse Reinforcement Learning* · [Paper](https://doi.org/10.1155/2022/4451427) · [8](https://openalex.org/W4304123848) | **Abstract.** Uses a mixture-density network fitted from 2017 NFL data to generate stochastic transitions, then maximum-entropy inverse RL to infer a reward and derive a policy. Closest AI precedent for learning a coach objective from behavior. The abstract does not establish a joint clock, timeout or defense policy. |
| 16 | Urschel & Zhuang (2011), *Are NFL Coaches Risk and Loss Averse?* · [Paper](https://doi.org/10.2202/1559-0410.1311) · [20](https://openalex.org/W2127999969) | **Earlier review, full text.** Uses observations of regular and onside kickoffs and ensuing possession values to infer risk and loss aversion. Direct decision evidence for a related coach action. The study's 2009 rules and sample make it a methodological comparator for today's onside decision. |
| 17 | Rosen & Wilson (2007), *An Analysis of the Defense First Strategy in College Football Overtime Games* · [Paper](https://doi.org/10.2202/1559-0410.1049) · [12](https://openalex.org/W1999124374) | **Abstract.** Studies the decision to start on offense or defense across 328 college overtime games. Only four teams winning the coin toss chose offense first, illustrating how little historical support there can be for comparing a rarely chosen alternative. The action is choosing possession order under college overtime rules. |
| 18 | Goff & Locke (2018 online), *Revisiting Romer* · [Paper](https://doi.org/10.1177/1527002518798686) · [8](https://openalex.org/W2890224933) | **Abstract.** Compares observed fourth-down choices against points and win maximization using 2002–2013 NFL data. Separates decision benchmarks from a model of coaches' risk preferences. Helps distinguish an empirical coach from a win-maximizing comparator. |
| 19 | Alamar (2010), *Measuring Risk in NFL Playcalling* · [Paper](https://doi.org/10.2202/1559-0410.1235) · [12](https://openalex.org/W2009337558) | **Abstract.** Compares the risk and mean expected points of run and pass choices using 2005–2008 NFL plays. Finds some situations in which passing yields higher expected value at lower measured risk. The time a play consumes and the value of the next possession are separate late-game trade-offs. |
| 20 | Laviers & Sukthankar (2011), *A Real-Time Opponent Modeling System for Rush Football* · [Paper](https://www.ijcai.org/Proceedings/11/Papers/412.pdf) · [15](https://openalex.org/W113006417) | **Abstract.** Uses opponent recognition and UCT to repair an offense's plan during a play in the *Rush 2008* simulator. The novel comparison is adaptation to an opponent after new information arrives. The decisions happen inside plays in an arcade simulator with a different state and reward. |
| 21 | Emara, Owens, Smith & Wilmer (2017), *Serial Correlation in National Football League Play Calling and Its Effects on Outcomes* · [Working paper](https://mpra.ub.uni-muenchen.de/58907/) · [13](https://openalex.org/W2247041526) | **Working-paper abstract.** Extends Kovash and Levitt's evidence on coaches alternating run and pass. This motivates testing whether an empirical opponent model should see recent calls. It studies historical associations rather than optimizing game management. |
| 22 | Roach & Owens (2024), *Updating Beliefs Based on Observed Performance* · [Paper](https://doi.org/10.1177/15270025231222633) · [7](https://openalex.org/W4390613435) | **Abstract.** Finds observed fourth-down decisions respond more strongly to prior failures than successes within a game. A candidate feature for simulating historical coaching behavior. The study's behavioral result does not establish the optimal response to earlier outcomes. |
| 23 | Owens & Roach (2018), *Decision-Making on the Hot Seat and the Short List* · [Paper](https://doi.org/10.1016/j.jebo.2018.02.023) · [17](https://openalex.org/W2790859596) | **Abstract.** Estimates firing and promotion risks from information available before the college season, then relates them to fourth-down conversion attempts. The reported patterns suggest job incentives matter for modeling an empirical coach's behavior. The study does not produce a late-game optimal policy. |

The [earlier review](yardage-and-decisions.md) also covers
[Goldner's drive model](https://openalex.org/W1997624414) (39 citations),
[Chan et al.'s points-gained model](https://openalex.org/W3124606219) (10),
and [Kovash and Levitt's minimax test](https://openalex.org/W1555113634) (65).
These are supporting value, transition and behavioral studies. For a
win-probability leaf, [Lock & Nettleton](https://openalex.org/W630883101)
(68) is a forecast from historical NFL states with timeouts among the predictors.
For the rubber-band question, [Fry & Shukairy](https://doi.org/10.1515/1559-0410.1362)
([18](https://openalex.org/W1975188192)) match NFL game situations and find little
evidence for improved performance after purported momentum-changing plays.
Their exclusion of very large margins makes that study complementary to the
Side Quest analysis of large leads. [Dutta et al.](https://doi.org/10.1515/jqas-2019-0052)
([14](https://openalex.org/W3033227804)) offer coverage labels from tracking.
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

Luna (medium), Gemini 4 Hydrogen (medium) and the author ran overlapping
searches in OpenAlex. Query families included NFL end-game clock management
and timeouts, end-of-half strategy and field goals, punt/go/kick win
probability, American football play-calling stochastic games and inverse RL,
late-game prevent defense, and post-touchdown dynamic programming. The earlier
review, retrieved papers' references and practitioner methods led to additional
lookups by author, title and DOI, including the Boronico–Newbert, Sackrowitz,
and Patek–Bertsekas lines. Follow-up queries in Crossref and reference
checks from Yam and Lopez, Sackrowitz, Beasley et al., and Wilson recovered
older fourth-down, conversion, icing and overtime work. The Side Quest
sitemap and video companion resolved
the “rubber band” lead.

Counts are OpenAlex `cited_by_count` as retrieved on December 8, 2026 UTC.
Working papers and journal versions are grouped, using the published record's
count when available and never summing counts across versions. The OpenAlex
public request budget limited some forward-citation queries. Older chapters
and some newer or practitioner works have thin indexing. The ranked list is
the verified set found by this search and scope, with direct misses retained
above for future retrieval.
