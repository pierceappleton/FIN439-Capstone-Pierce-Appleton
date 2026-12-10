# FIN 439 Capstone: Connecting My Palantir Valuation to an Endowment Portfolio

**AI use:** Claude (Anthropic) helped with the code, debugging, tests and drafting this post. The AI feature in the app uses Purdue GenAI Studio. **The analysis and the decision are mine (Pierce Appleton).**

**Education, not investment advice.**

Pierce Appleton · FIN 439 AI Finance Applications · Purdue University · December 2026

---

For my FIN 439 capstone, I connected two projects I built earlier this semester into one system. This post covers what I built, what I found, and what I would recommend to an investment committee.

## Where I started

Project 1 was a discounted cash flow (DCF) valuation of Palantir (PLTR), built from Palantir's 10-K and 10-Q. It values Palantir at $16.66 per share in the low case, $30.12 in the base case and $65.91 in the high case. Palantir was trading at $189.40 on October 5, so my recommendation was not to buy.

Project 2 was an allocation tool for the Meridian Foundation, a fictional $100 million education endowment. The endowment needs to earn inflation plus 4% a year, which I modeled as 6.5%. It also has to keep at least 3% in cash-like holdings for payouts and stay easy to sell. The tool landed on 60% Treasury bills (BIL) and 40% global stocks (VT).

Both projects worked on their own, but they did not talk to each other. Neither one could answer whether the endowment should own Palantir.

## What I built

The capstone links the two. The value range from Project 1 is turned into an expected yearly return for Palantir. I assume the price moves toward my value over five years, so the formula is (value ÷ price)^(1/5) − 1. That return goes into the Project 2 optimizer, which picks the lowest-risk mix that still hits 6.5% and follows every mandate rule.

At $189.40, Palantir's expected return is -30.8% a year in the base case. The optimizer gives Palantir 0%. The endowment stays at 60% BIL and 40% VT, which passes all seven mandate checks.

The system runs as a web app. You can change Palantir's price, the time horizon or any of the limits and see the answer update.

## What I found

The two tools disagree, and that was the most useful finding.

If the optimizer uses Palantir's past returns, about 65% a year over the last five years, it puts 5% of the fund in Palantir. That is the most I allow in a single stock. If it uses my valuation, it puts in 0%. I trust the valuation more. The past returns came from a run-up in the stock price, not from the cash the business actually produces.

There is a second gap. Under my Project 1 rule, Palantir becomes worth buying below $24.09. The optimizer would not add it until the price fell below about $7. A stock that swings this much only helps a careful endowment if its expected return is very high. So a stock can pass my valuation test and still never make it into the portfolio. That is why I am only recommending the system for screening ideas, not for deciding how much to buy.

## Testing my prediction

Before any code was written, I wrote a prediction with AI closed for what would happen if Palantir dropped from $189.40 to $60. I committed it to GitHub first, so the timestamp shows it came before the results. All five predictions held. The DCF did not change, the expected return improved but stayed negative, and Palantir stayed at 0%.

What I could not predict was the size of the change. The base-case return moved about 18 percentage points, from -30.8% to -12.9%. The high case also turned positive at $60.

## How I used AI

The AI feature reads the segment table in Palantir's 10-Q. When the filing is converted to text, the table becomes a list of numbers with no labels. Regular code cannot reliably tell which number is government or commercial revenue for which period. Purdue's GenAI Studio reads it, and my code checks every number against the filing and my Project 1 data before using it.

I tested two different models. Both returned the same correct numbers. I then asked one of them to calculate the growth rates, and it got two out of five wrong even though the formulas were right. Because of that, the AI only reads the numbers and the code does all the math.

I also used Claude to help write the code and the documents. I reviewed every file before it went into my repository and made corrections if needed.

## My recommendation

1. **Do not buy Palantir.** At $189.40, the price is far above what the business's cash flows support in any of my cases, and there is no margin of safety.
2. **Approve the system for screening only.** The system is good for deciding whether a stock deserves a closer look, but not yet for deciding how much to buy.

I would look at Palantir again if the price falls below $36, or if new results show the company can grow much faster for much longer than my model assumes.

The code, my decision memo and my full validation record are in my GitHub repository.
