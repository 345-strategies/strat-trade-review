# Mindset and behavior

Principles first, then the failure patterns, each with how it shows up in fills and one concrete fix.

## Principles

1. **Think in probabilities.** Even a textbook setup loses plenty of the time; your edge only shows up over a large sample. One trade—win or lose—doesn't validate or invalidate the setup. (Mark Douglas, *Trading in the Zone*.)
2. **Grade process separately from P/L.** Ask two questions after every trade: did I follow the plan, and did it make money? A planned trade that stops out is fine. A sloppy entry that gets lucky is the one that does real damage, because it reinforces a bad habit. (Annie Duke calls outcome-only grading "resulting" in *Thinking in Bets*.)
3. **Decide before entry.** Set your trigger, stop, size, first target, and runner rule before the order goes in. Once you're live and watching P/L tick, loss aversion kicks in (Kahneman and Tversky)—you shouldn't be inventing rules mid-trade.
4. **Budget for -1R losses.** Planned stops are ordinary overhead for catching the +2R and +3R moves.
5. **Consistency beats brilliance.** Running the same setup, sizing, and rules every session is the only way your journal gives you clean data to improve on.
6. **Review your best trades too.** Don't spend all your review time on losers—look at what your cleanest winners had in common so you can repeat them. (Brett Steenbarger, *The Daily Trading Coach*.)
7. **Name what you're feeling before you click.** Bored, rushed, tilted, or afraid—spotting the feeling is a cue to pause and check your plan before putting money at risk. (Denise Shull, *Market Mind Games*; Steenbarger.)

## Failure patterns

| Pattern | How it shows up in the fills | The fix (one rule) |
|---|---|---|
| **Averaging down** | Adds at worse prices with no new trigger; `AVERAGED_DOWN` flag; losses past -1R | "I only add on a new trigger in my direction, with the stop moved so total risk stays at 1R." |
| **Moving or ignoring the stop** | Losses bigger than -1R; holding through the C1 level | Put the stop order in with the entry. If it must be mental, set an alert at the level and act on the first touch. |
| **Cutting winners early** (the disposition effect: selling winners too soon and holding losers too long; Shefrin and Statman) | Many small wins, average win smaller than average loss; exits well before the target with no opposing trigger | Scale-out plan decided at entry: half at T1, stop to breakeven, trail the rest under each completed bar of your trail timeframe. |
| **Revenge trading / tilt** | Faster, larger trades right after a loss; R gets worse as the day goes on | Daily loss limit, plus a mandatory 15-minute break after two losses in a row. |
| **Overtrading** | Many trades, small or negative expectancy, commissions eating the edge; entries with no named trigger | Maximum trades per day (for example 3). Each entry must name its combo and timeframe before the order. |
| **FOMO and chasing** | Entries far past the trigger, after the move; `EARLY_SESSION` entries on the open's first bars | "If I missed the trigger by more than 0.5R, I wait for the next one." If waiting out the open is your rule, set `--caution-until`. |
| **Fighting continuity** | `AGAINST_CONTINUITY` / `AGAINST_FTFC` flags on entries that weren't reversals | Against continuity, only an exhaustion reversal; otherwise wait for continuity or pass. |
| **Size creep after wins** | Position size grows after a green streak, then one loss erases the streak | Size is set by the risk % on the current account, never by mood. Recompute only weekly. |
| **Freezing / hesitation** | Valid triggers skipped after a loss; late entries | Smaller size for the next three trades so the loss of each feels survivable; keep taking the triggers. |
| **Hope / no exit plan** | Options held to near zero; "it'll come back" | Every trade has a stop or a premium you accept losing at entry. Time stop for options: out if the move hasn't started within N bars. |

When you name a pattern, show the evidence from their trades ("3 of your 5 adds were below your first fill, and those trades averaged -2.1R"), then give the one rule.

## Routines

- **Before the session (5 minutes):** mark the levels (prior day high/low, prior close, the opening range once set), note continuity on the 60m and Day, write the day's loss limit and max trades on a sticky note.
- **Before each entry (the checklist in `assets/trading-plan.md`):** trigger named, stop at C1, size from the calculator, target, runner rule, continuity check, "how do I feel" in one word.
- **After each trade (2 minutes):** log the R, the setup, whether the plan was followed (yes or no), and one word for how it felt.
- **After the session:** one sentence: what I did well, what I'll do differently. Weekly: run `risk_calc.py stats` on the week's R list and look at plan-followed versus not.

## If-then plans

Rules stick better phrased as "if [situation], then [action]" (implementation intentions; Peter Gollwitzer's research). Help the trader write two or three:

- If I take my second loss of the day, then I stand up and leave the screen for 15 minutes.
- If price is past my trigger by more than half my risk, then I don't chase; I wait for the next trigger.
- If I hit my daily loss limit, then I close the platform and write my journal entry, nothing else.
- If I want to add to a losing position, then I ask whether there is a new trigger; if not, no add.
