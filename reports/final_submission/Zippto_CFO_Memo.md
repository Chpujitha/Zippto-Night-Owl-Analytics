# CFO DECISION MEMORANDUM

**TO:** Chief Financial Officer, Zippto  
**FROM:** Analytics Team (Prepared by Pujitha Chittiboyina)  
**DATE:** 25 December 2026  
**SUBJECT:** Profitability Assessment of Midnight-to-4 AM Delivery  
**DECISION REQUIRED:** Should Zippto scale free night delivery?

---

### 1. Recommendation

**Do NOT scale free night delivery — MODIFY the night program.**  
Stop the permanent `₹0` free night delivery subsidy immediately, retain and optimize night delivery in higher-density cities (**Bengaluru** and **Mumbai**), and review dark-store operating footprint and hours in low-volume cities (**Gurugram** and **Hyderabad**).

---

### 2. Three Key Evidence Points

1. **Strong Night Demand & Repeat Loyalty:** Since launch (28 Sep – 22 Nov 2026 IST), Zippto delivered **29,343** night orders (**16.89%** of **173,726** post-launch orders). **85.72%** of night buyers (**7,687 / 8,968**) placed 2 or more night orders, and **86.31%** also ordered during the daytime *(observational/descriptive only — does not establish a causal daytime effect)*. Separately, in the randomized experiment, there was no statistically significant evidence that free night delivery reduced daytime ordering during the observed experiment period (daytime orders/user: `+0.0326`, 95% CI `[-0.0260, +0.0912]`, `p = 0.275`).
2. **Positive Variable Margin, Negative Fully Allocated Margin:** Each night order earns **+₹48.71** in variable contribution margin (`₹33.37 L` net revenue − `₹17.02 L` rider cost − `₹2.05 L` packaging). However, keeping **16** stores open across **896** eligible store-nights adds **₹20.61 L** in fixed cost (`₹2,300/store-night`, or **₹70.23/order**), producing an **official** night contribution margin of **−₹631,513.43 (−₹21.52/order)** vs **+₹97.17/order** during the day. *(Supplemental non-official sensitivity subtracting `22% × linked refunds`: **−₹714,893.05** [−₹24.36/order], confirming refunds widen the loss further without changing the decision.)*
3. **Free Night Delivery Reduces Profit While Lift Fades:** In the **42,000-user** randomized experiment (`21,098` free delivery vs `20,902` control), waiving the `₹25` delivery fee lifted night orders per assigned user by **+14.85%** (`0.7467` vs `0.6501`, 95% CI `[+9.99%, +19.72%]`, `p = 1.66e-10`), **but lowered variable CM by ₹12.48 per assigned user** (`₹27.82` vs `₹40.30`, `−30.96%`, `p = 5.50e-48`). Conversion (`p = 0.377`) and customer-level AOV (`p = 0.884`) did not change significantly. Exploratory weekly lift declined from **+36.57%** (Week 1) to **−0.03%** (Week 8, `p = 0.994`).

---

### 3. Main Business Risks

- **Severe city-level losses:** Every city pays **₹5,15,200** in fixed store costs (4 stores × 56 nights). **Hyderabad (−₹52.14/ord; −₹2,63,896 total)** and **Gurugram (−₹50.65/ord; −₹2,65,380 total)** lose far more per order than **Mumbai (−₹9.41/ord; −₹84,422)** and **Bengaluru (−₹1.77/ord; −₹17,816)**.
- **Fixed cost vs volume gap:** At current blended economics (`+₹48.71` variable CM/order), each store needs **~47.2 orders/night** to break even vs **32.75** observed.
- **Fading promotion & revenue leakage:** Continuing `₹0` delivery fees erodes margin without growing the night buyer base.
- **Quality & SLA gaps:** Night refund rate is higher (**2.72%** vs **1.81%** day). On-time % is **80.31%** night (15-min SLA) vs **66.58%** day (stricter 10-min SLA) — not directly comparable, and daytime SLA misses warrant attention.

---

### 4. Recommended Actions

1. **End permanent `₹0` free night delivery** immediately; test targeted or minimum-order-value fee thresholds in a new controlled experiment before offering subsidies again.
2. **Consolidate or adjust night hours in Gurugram & Hyderabad** after reviewing store-level order density (currently `22.6–23.4` orders/store-night vs `40.1–45.0` in Mumbai & Bengaluru).
3. **Focus night operations & retention on Bengaluru and Mumbai**, preserving high-repeat customers (`85.72%`) rather than cutting prices blindly.
4. **Investigate night refund drivers (`2.72%`)** and daytime 10-min SLA misses (`66.58%`) to protect customer experience and gross margin.
5. **Re-evaluate after a fresh post-change window**, incorporating city-specific rent, staffing, and corporate overhead costs outside the current `cost_sheet.json`.

---

### 5. Final Decision

**SELECTIVELY CONTINUE & MODIFY — Do NOT scale free night delivery.** Night delivery shows real, repeat customer demand, but profitability requires eliminating unprofitable fee subsidies and matching fixed night-store capacity to local city order density.
