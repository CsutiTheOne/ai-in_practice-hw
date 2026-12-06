# AI In Practice Homework

Csutár Márk Tibor (`LMVWRE`)  

## Chosen Assignment

9. Climate change in Hungary: a data story Write a scrollytelling page on 70 or more years of temperature, precipitation, heatwave days and drought indices. Include trend tests and a simple downscaling or extrapolation model. Data: HungaroMet open data portal (odp.met.hu), Open-Meteo Historical Weather API (ERA5), Copernicus Climate Data Store.

## Deliverables

- **Public git repo:** [repo](https://github.com/CsutiTheOne/ai-in_practice-hw)
- **Deployed URL:** [page](https://csutitheone.github.io/ai-in_practice-hw/)
- **README on usage:** Part of repo
- **Experiences & lessons learned:** Is this file.


## AI Assistants Used

Prologe: *I originally planned to use Google Antigravity, due to previous great experience learned at another course this simester. Hovewer, due to me overlooking the ambiguity of my prompts: It started implementing the entire project in 1 run, resulting in my usage quota turning into a bushfire. This is a great demonstation of the importance of prompt engineering techniques, and different workflows presented during this course.*

**The assistants I used for the actually produced solution:**
- **ChatGPT:** For the planning phase. Reason behind choice is already having a subscription.
- **Github Copilot:** Free plan, with copilot fusion, where each prompt is routed to a model/agent it finds most suitable for the described task.


## Workflow 

1) **Planning:** I used ChatGPT to brainstorm step-by-step together, to produce a complete specification for the final goal, as well as how the work should be braken down into consecutive steps. The produced specification is included in the repo as [SPECIFICATION.md](SPECIFICATION.md). The other result of this phase are preproduced ptompts to pass to the actual coding agent implementing it. These can be found in **./prompts/** folder.
    - **Summary of key prompts:** 
        - Step by step brainstorming to create a specification
        - Exchanging messages on proposed solutions, and my confirmations/choices what the include/modify.
        - Which data source should be used, in what format, adressing api call limit.

2) **~~Slave driving~~ Implementing:** After manually downloading Budapest part of the data, I sequentually passed each prompt markdown from the prompts folder to copilot, and oversaw it working and which commands it wanted to execute.
    - Key prompts for this phase are the ones in prompts folder
    - Interesting observations: 
        - When I wanted to see how far it got by asking "How can I see what's done so far in the browser"? It assumed the finishline is reached and proposed changes to the specifications to exclude what is still waiting for implementation.

3) **~~Slop maintenance~~ Debugging:** 
    - UI/UX issues
        - **Summary of key prompts:** Ask-act prompt pairs. First in ask mode, I described what the experienced issues with the page in detail (plots hard to make out, or were empty), and asked how it can be fixed. Then in agent mode told copilot to proceed.
        - Issue copilot couldn't fix: At first the sticky charts overhang their chapter, covering up text at the end the previous chapter. The current fade in is a workaround I instructed it to go with after multiple turns of failed fix attempts.
    - Download missing data
        - First the map charts were left out. After investigating why, it turned out the data I brainstormed with chatGPT to provide was actually insufficient to the requirements in specification.
    - Originally planned to predict future trends until 2035, but the resulting chart turned out to be underwhelming. So at the end I instructed copilot modify and rerun the data preprocessing pipeline to extend it to 2050.


