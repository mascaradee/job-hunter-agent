import dotenv

dotenv.load_dotenv()


from crewai import Crew, Agent, Task
from crewai.project import CrewBase, task, agent, crew
from crewai.knowledge.source.text_file_knowledge_source import TextFileKnowledgeSource
from models import JobList, RankedJobList, ChosenJob
from tools import web_search_tool

# resume_knowledge = TextFileKnowledgeSource(
#     file_paths=[
#         "resume.txt"
#     ]
# )

@CrewBase
class JobHunterAgent:

    @agent
    def job_search_agent(self):
        return Agent(
            config=self.agents_config["job_search_agent"],
            tools=[web_search_tool]
        )

    @agent
    def job_matching_agent(self):
        return Agent(
            config=self.agents_config["job_matching_agent"],
            # knowledge_sources=[resume_knowledge] # ai에게 필요한 지식?을 전달
            knowledge_sources=[TextFileKnowledgeSource(file_paths=["resume.txt"])]
        )
    @agent
    def resume_optimization_agent(self):
        return Agent(
            config=self.agents_config["resume_optimization_agent"],
            # knowledge_sources=[resume_knowledge]
            knowledge_sources=[TextFileKnowledgeSource(file_paths=["resume.txt"])]
        )
    @agent
    def company_research_agent(self):
        return Agent(
            config=self.agents_config["company_research_agent"],
            # knowledge_sources=[resume_knowledge],
            knowledge_sources=[TextFileKnowledgeSource(file_paths=["resume.txt"])],
            tools=[web_search_tool]
            
        )
    @agent
    def interview_prep_agent(self):
        return Agent(
            config=self.agents_config["interview_prep_agent"]
        )

    @task
    def job_extraction_task(self):
        return Task(
            config=self.tasks_config["job_extraction_task"],
            output_pydantic=JobList # 결과물이 어떤 형태의 model인지 연결
        )
    @task
    def job_matching_task(self):
        return Task(
            config=self.tasks_config["job_matching_task"],
            output_pydantic=RankedJobList
        )
    @task
    def job_selection_task(self):
        return Task(
            config=self.tasks_config["job_selection_task"],
            output_pydantic=ChosenJob 
        )
    @task
    def resume_rewriting_task(self):
        return Task(
            config=self.tasks_config["resume_rewriting_task"]
        )
    @task
    def company_research_task(self):
        return Task(
            config=self.tasks_config["company_research_task"],
            context=[
                self.job_selection_task()
            ]
        )
    @task
    def interview_prep_task(self):
        return Task(
            config=self.tasks_config["job_extraction_task"],
            # 바로 전에 끝난 태스크만 있는 것이 아니므로, 전전 output들을 참조해야 할때
            context=[
                self.job_selection_task(), 
                self.resume_rewriting_task(),
                self.company_research_task()
            ]
        )
    
    @crew
    def crew(self):
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            verbose=True
        )
    

JobHunterAgent().crew().kickoff(
    inputs={
        "level": "Senior",
        "position": "React Developer",
        "location": "Korea",
    }
)