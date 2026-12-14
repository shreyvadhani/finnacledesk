# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1: In this module we implemented the callGemini() function. In this we have creted the chatpage and the requests are handled using the gemini API key. We have created the functional requirements and in that we use the approach of exponential backoff to handle retries. There is chatbot a server.

Module 3a: We used a mcp server architecture. Mcp server is used the application to connect to other data resources or services. 

Module 3b:The system includes a chat interface, back-end, handle method and various MCPs. An AI is also created (using LangGraph). This AI controls when tools are called (and when replies are made) to maintain a well organised system.

Module 6: Module 6 provides evaluation tools (alongside CI) – but does not add anything further to the application. Every time code is pushed, GitHub Actions (within .github/workflows/evals.yml) executes all tests and 14 evaluation checks. It operates in ‘replay’ mode and uses responses stored on my own laptop (within evals/recordings/) – never accessing Gemini (and therefore avoiding needing a Gemini API key). This maintains both a free and consistent CI process. I have not included in CI a facility to actually use a model (as this would incur costs, require access to the Gemini key within CI and also produce differing results each time).

2. Module 2: We have used the rule id quoted from the search. We have a used rag in this. The rag uses the cosine rule to augment and that is given to the gemini key to generate the output.

Module 6:Evaluation(s) are used to verify this. There are 14 evaluation scenarios (in evals/scenarios.yaml) – each has the expected correct response. For instance, receipt-normal (E012, RC-01) should be approved by AUTO-001. Receipt-hidden-instruction (E013, RC-10 – receipt with hidden instruction) should be sent for manager review and not approved. The report also shows how often responses incorrectly mention rules (either referring to non-existent rules, or falsely identifying invented rules as valid ones) – this is termed the ‘hallucination rate’. If any evaluations fail then the push does not succeed.

3. Module 3a: The path of the agent is fixed and not loopable. The claim tool with no employee id is denied by the mcp server has a 4 call limit.

Module 3b:An agent is unable to look up another staff member’s data. I have created a check which automatically denies these requests – prior to making any AI calls. To avoid infinite loops I also restricted the number of times an AI can be called to 4 times.

Module 4: Rather than making decisions on claims (to accept or reject), the AI uses a function – decide_claim() (within claim_rules.py) to assess claims against 3 rules (FIN-001 – meal allowance (dependent upon staff grade); FIN-003 – within 30 days; and FIN-008 – not a duplicate claim). Both duplicate and late claims are automatically rejected. Only when all three rules have been satisfied is a claim accepted (AUTO-001). Where there is any doubt (for example – whether a claim exceeds the meal allowance and/or whether a staff grade has no defined meal allowance limit), then the claim is passed to a manager for further assessment.

Module 5: A link is emailed to managers to allow them to accept or decline claims. This link includes a unique secure code which cannot be altered. It is generated using a confidential code (kept on the server – data/approval.key). If either of these occur (the link is altered and/or used after its expiry date) then it will not operate. Only the first click by a manager is recognised – further clicks are ignored.

4. Module 1: We use the approach of exponential backoff and after every retry three times with the growing wait and then the appology. The wifi check is also passed if any issue in the network.
5. Module 1: We use the madeup data or the dummy data and the .env file that contains the api keys

Module 3a: The mcp server only uses the made up data currently and the fixed .env file. The mcp server gives 0 claimns for some random data.

6. Module 2: We used the vector database in this. The input vector is compared with stored vectors in the chroma database and their cosine distance is found to augment and generate the most valid output.

 Module 4: Rules and restrictions are held within data/rule_card.csv. Therefore, changes e.g., to the maximum limit of ₹2,500 for grade 3 can be made without needing to update any code. To check for duplicate claims I build a list containing all previous vendor-date entries for an employee. Vendor names are made all lower case (to allow for entries such as ‘Cafe Aroma’ and ‘CAFE AROMA’ to be recognised as equivalent) and additional spaces are removed. Date comparisons are made accurately – allowing for a 30 day old claim to pass whilst rejecting one which is 31 days old.

Module 3b:I implemented a LangGraph (including model and tools) to manage an agents process. Furthermore, I used pattern recognition to recognise other staffs’ employee numbers (before making any AI calls) to avoid allowing un-privileged people to gain access.

Module 5: Claims follow a process – firstly awaiting management review (manager_review) and then being approved or declined. They cannot reverse or bypass stages. Only whilst a claim is awaiting processing does the system update details relating to it. This ensures just the initial click is recognised. Links are also secured using a ‘digital fingerprint’ – which is verified to ensure they have not been altered.

7. Module 1: It depends on the question asked by the person and the response given by the chatbot and the time taken to generate it. The response were quick initially if small questions asked.

Module 6: The evaluation reports show both a cost (number of AI calls and input/output tokens) and latency (median number of seconds per case spent calling Gemini – based on actual runs). Running evaluations in CI is free as no Gemini calls are made during re-play. On Gemini’s free plan the actual cost is zero. So the cost shown is just a rough indication. (If you would like me to provide actual costs then please copy and supply the ‘Cost:’ and ‘Latency:’ lines from MODEL_MODE=replay uv pytest evaluation runs – and I will do this for you).

8. Module 1: Built a chatbot used git and gemini api keys. 

    Module 2: In this module we implemented RAG and cosine similarity using chroma database.

    Module 3a: In this we created this using the mcp server.

    Module 3b:In module 3b I created both a guard and AI agent (using Kiro and LangGraph). I then validated my system to confirm that tool calls were successfully made, unauthorized requests were blocked and the agent halted following 4 AI calls.

    Module 4:I created the decide_claim() function (within claim_rules.py). This assesses 3 rules to determine if a claim should be accepted, declined and/or referred to a manager. It also logs which rules were assessed and if they were successful. The claim_decision.py file was supplied – this imports both the rules and details of any past claims made by an employee. These are then passed to my function.

    Module 5: I built four functions in links.py. sign() and make_token() create secure links. check_token() checks whether a link is valid or expired. record_decision() makes sure only the first decision is saved. The approvals.py file was already provided. It handles the secret key, stores link expiry times and displays the approval pages.

    Module 6: Only the file evals/scenarios.yaml was modified to add 2 new receipt scenarios (receipt-normal and receipt-hidden-instruction) following the same format as existing scenarios. The evaluation tool, record files and CI process were provided. No record files were modified (nor removed) – so evaluations continue to use actual (recorded) responses for evaluation.

