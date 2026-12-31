title: AI answers in seconds. Who checks if it's right?
summary: AI models already write queries that run without errors and return the wrong number. What changes the result is how the data is prepared, and that can be learned.
slug: ai-answers-in-seconds-who-checks

Someone on the board asks the AI assistant how much the store sold last quarter. The answer arrives in seconds, well written, with a round number. Nobody in the room knows the number is wrong, because nothing failed.

This is a serious risk in data work. A broken query warns you. A query that runs and adds up the wrong thing warns no one.

## The problem shows up in tests

In 2026, two researchers put 99 business questions to three leading AI models, over a retail database with 25 tables. When the models saw only the structure of the tables, they got about half of the answers right. When they also received a short document, about 4 KB, explaining what each piece of data means, they passed two thirds.

<figure class="chart" role="img" aria-label="Accuracy of the three models. With table structure only: 50.5%, 46.5% and 45.5%. With the context document: 67.7%, 68.7% and 68.7%.">
<p class="cap">Correct answers to 99 business questions</p>
<div class="row"><b>Model 1</b><i style="--v:50.5%"><span>50.5%</span></i><i class="on" style="--v:67.7%"><span>67.7%</span></i></div>
<div class="row"><b>Model 2</b><i style="--v:46.5%"><span>46.5%</span></i><i class="on" style="--v:68.7%"><span>68.7%</span></i></div>
<div class="row"><b>Model 3</b><i style="--v:45.5%"><span>45.5%</span></i><i class="on" style="--v:68.7%"><span>68.7%</span></i></div>
<p class="key"><span>Table structure only</span><span class="on">With the context document</span></p>
</figure>

Two things matter here. Changing the model made almost no difference; explaining the data did. And even with the explanation, about three in every ten answers were still wrong.

One caveat: the authors work for a company that sells this kind of context layer, and the test used a single database. Take it as a sign, not as a rule.

## How the wrong number is born

Here are two examples from my open projects, with the code on GitHub.

**The sale that appears twice.** I worked with the public Google Analytics data of an online store. There were 5,692 purchase events in the period. But 335 were repeated and 906 had no order number. After cleaning, 4,451 orders were left. Anyone who counts purchases straight from the raw table finds 28% more.

This is the most obvious query for someone who only knows the column names. It runs and returns 5,692:

    SELECT COUNT(*) AS purchases
    FROM events
    WHERE event_name = 'purchase'

And this is the query of someone who knows what an order is. It returns 4,451:

    SELECT COUNT(DISTINCT transaction_id) AS orders
    FROM events
    WHERE event_name = 'purchase'
      AND transaction_id IS NOT NULL

The difference is two lines of SQL and one decision. The 906 purchases with no number may well be real sales, but there is no way to know if any of them is repeated. I chose to leave them out and report how many there are. Another company may decide differently. What can't happen is the AI deciding on its own and telling no one.

**The target that isn't the same for everyone.** In a customer service project with synthetic data, one partner had a service level of 88%. It looks great. But its contract asks for 90%, while others ask for less. The right answer to "who is missing the target?" depends on a table of contracts. If the AI doesn't know that table exists, it measures everyone with the same ruler and gets it wrong without noticing.

In both cases the AI didn't fail at programming. Nobody had told it what an order is, or what a target is.

## The document almost every company is missing

What helped the models in the test was ordinary text, written by someone who knew the data. For the two examples above, it would start like this:

    Order
      A purchase with an order number. Count each number only once.
      Purchases with no number stay out of the total and are reported apart.

    Service level
      Contacts answered within the waiting limit of the contract.
      The limit and the target change by partner and by channel.
      Always join the contracts table. Never use a single target.

    Watch out
      The stock table is a snapshot of the day. Don't add up different days.
      Revenue uses the order date, not the delivery date.

Almost none of this is technical. These are agreements between departments that today live in the heads of two or three people. Writing the document often reveals an old problem: sales and finance use the same word for different numbers.

The warning about stock comes from the test itself. One of the errors the authors describe was adding up stock snapshots from different dates. The sum works, the total is huge and it means nothing.

Text alone has a limit. It guides, but it doesn't enforce. For the numbers that go to the board, the bank or the auditor, the definition has to become a ready-made measure in the data model, which the AI looks up instead of recalculating. Text is for exploring; the ready-made measure is for deciding.

## What the market is seeing

Worldwide, the consultancy Gartner predicted in 2025 that 60% of AI projects without prepared data would be abandoned by the end of 2026. It is a forecast, not a measurement, and it applies only to those who didn't prepare their data. In the same research, 63% of organizations didn't have, or didn't know if they had, the right data management practices for AI.

Among people who work with data, the annual dbt Labs report, with 363 professionals, shows the imbalance: 72% prioritize using AI to write code, and only 24% to test and monitor their pipelines. At the same time, 71% worry about wrong answers reaching the people who decide.

In Brazil, the TIC Empresas survey by Cetic.br shows that AI use went from 13% to 17% of companies with ten or more people between 2024 and 2025. Among large companies it reaches 50%. Of the large ones that don't use it yet, 36% mention a lack of skilled people and 28% mention the availability or quality of their data.

The tool is within reach. What is missing is reliable data, and people who know how to prepare it.

## What is worth learning now

Writing SQL from scratch is worth less than it used to be. Knowing if the result is right is worth more. For anyone working with data, I would put the energy into five things:

1. **Define before you calculate.** Write, in one sentence, what counts as a sale, an active customer or a delay. Keep it where the AI can read it.
2. **Model well.** Tables with one row per order, clear names and keys that work leave less room for error, for people and machines.
3. **Test the data, not just the code.** Total equal to the source, no repeated keys, values within the expected range. If a test fails, the number doesn't go out.
4. **Control access.** An assistant that reads everything also shows everything. Permissions have to apply to the question asked in plain language, not only to the report.
5. **Use AI in your own work, and review it.** It speeds up code, documentation and tests. Checking is still the job of whoever signs it.

## Where a company can start

It doesn't take a big project. Pick ten questions that management asks every month and answer each one by hand, with the number checked. That is your answer key.

Then ask the AI the same ten questions, each one written in three ways, because people don't ask alike. Compare with the answer key and sort the errors by cause:

- **Definition:** nobody wrote down what the word means.
- **Model:** the table mixes different things or repeats rows.
- **Access:** the answer showed something that person shouldn't see.
- **Ambiguous question:** the AI should have asked back instead of answering.

Fix, repeat the test and only then open it to more people. Keep the ten questions: they become the test you run every time someone changes a table or switches the AI model.

By the end, you know two things no vendor presentation will tell you: which questions you can trust, and how far away the others are.

## Sources

- [Semantic Layers for Reliable LLM-Powered Data Analytics](https://arxiv.org/pdf/2604.25149), Rumiantsau and Fokeev, 2026
- [Lack of AI-Ready Data Puts AI Projects at Risk](https://www.gartner.com/en/newsroom/press-releases/2025-02-26-lack-of-ai-ready-data-puts-ai-projects-at-risk), Gartner, February 2025
- [2026 State of Analytics Engineering Report](https://www.getdbt.com/resources/state-of-analytics-engineering-2026), dbt Labs, April 2026
- [TIC Empresas 2025](https://cetic.br/media/docs/publicacoes/2/pt-br/20260831091311/TIC_EMPRESAS_2025_PT_LIVRO.pdf) (in Portuguese), Cetic.br, 2026
- Open projects: [online store](https://github.com/vitorchavernue/ecommerce-product-analytics-bigquery) and [customer service](https://github.com/vitorchavernue/contact-center-sla-powerbi)
