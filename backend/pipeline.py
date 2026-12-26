from agents import build_reader_agent,build_search_agent,writer_chain,critic_chain

import re

PASS_SCORE = 7
MAX_REVISIONS = 2

def get_score(feedback: str):
    match = re.search(r"score\W*(\d+(?:\.\d+)?)\s*/\s*10", feedback, re.IGNORECASE)
    return float(match.group(1)) if match else None

def run_research_pipeline(topic:str) -> dict:
    state = {}
    #search agent working
    print("\n"+" ="*50)
    print("step 1 - search agent is working...")   
    print("="*50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages" : [("user", f"Find recent, reliable and detailed info about: {topic}")]
    })
    state["search_results"] = str(search_result['messages'][-1].text)
    print("\n search result ",state['search_results'])


    #step 2-reader agent
    print("\n"+" ="*50)
    print("step 2 - Reader agent is scraping top resources ...")   
    print("="*50)

    reader_agent = build_reader_agent()
    reader_result =  reader_agent.invoke({
        "messages": [("user",
                    f"Based on the ollowing search resuls about '{topic}',"
                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{state['search_results'][:800]}"
                    )]
    })
    state['scraped_content'] = str(reader_result['messages'][-1].text)
    print("\nscraped content\n", state['scraped_content'])

    #step 3 - writer chain

    print("\n"+" ="*50)
    print("step 3 -writer is drafting the report...")   
    print("="*50)

    research_combined = (
        f"SEARCH RESULTS : \n {state['search_results']}\n\n"
        f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"

    )
    state["report"] = str(writer_chain.invoke({
        "topic" : topic,
        "research" : research_combined
    }))

    print("\n Final report\n", state['report'])

    #critic report

    print("\n"+" ="*50)
    print("step 4 - critic is reviewing the report...")   
    print("="*50)
    
    state["feedback"] = str(critic_chain.invoke({
        "report":state['report']
    }))

    print("\n critic report \n", state['feedback'])

    # feedback loop: rewrite while the score is low
    best_score = get_score(state["feedback"])
    feedback = state["feedback"]
    for attempt in range(MAX_REVISIONS):
        if best_score is None or best_score >= PASS_SCORE:
            break
        print(f"\n score {best_score}/10, revising (attempt {attempt + 1})")
        report = str(writer_chain.invoke({
            "topic": topic,
            "research": research_combined
                + "\n\nREVIEWER FEEDBACK ON THE LAST DRAFT (use only facts from the research):\n"
                + feedback
        }))
        feedback = str(critic_chain.invoke({"report": report}))
        score = get_score(feedback)
        if score is not None and score > best_score:
            best_score = score
            state["report"], state["feedback"] = report, feedback

    return state

if __name__ == "__main__":
    topic = input("\n Enter search topic : ")
    run_research_pipeline(topic)