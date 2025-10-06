# Troubleshooting Guide

## ChromaDB Duplicate ID Error

### 문제 증상
```
chromadb.errors.DuplicateIDError: Expected IDs to be unique, found duplicates of: 076cddd461a498b504233e5c2664f32301ef7e78263d80c0b51fb443d39e8b5a in upsert.
```

### 원인
- 동일한 `TextFileKnowledgeSource` 인스턴스를 여러 에이전트에서 재사용할 때 발생
- ChromaDB에 같은 문서가 중복으로 추가되면서 ID 충돌 발생
- 기존 ChromaDB 저장소에 이미 동일한 ID가 존재하는 경우

### 해결 방법

#### 방법 1: 각 에이전트마다 개별 인스턴스 생성 (권장 - 근본적 해결)
```python
# Before (문제 발생)
resume_knowledge = TextFileKnowledgeSource(file_paths=["resume.txt"])

@agent
def job_matching_agent(self):
    return Agent(
        config=self.agents_config["job_matching_agent"],
        knowledge_sources=[resume_knowledge]  # 동일 인스턴스 재사용
    )

@agent
def resume_optimization_agent(self):
    return Agent(
        config=self.agents_config["resume_optimization_agent"],
        knowledge_sources=[resume_knowledge]  # 동일 인스턴스 재사용
    )

# After (해결)
@agent
def job_matching_agent(self):
    return Agent(
        config=self.agents_config["job_matching_agent"],
        knowledge_sources=[TextFileKnowledgeSource(file_paths=["resume.txt"])]
    )

@agent
def resume_optimization_agent(self):
    return Agent(
        config=self.agents_config["resume_optimization_agent"],
        knowledge_sources=[TextFileKnowledgeSource(file_paths=["resume.txt"])]
    )
```

#### 방법 2: ChromaDB 캐시 삭제 (임시 해결)
```bash
# Linux/Mac
rm -rf ./chroma

# Windows
rd /s /q chroma
```

프로젝트 루트의 `chroma`, `.chroma`, 또는 `db` 폴더를 삭제 후 재실행

**주의:** 이 방법은 임시방편이며, 코드를 수정하지 않으면 문제가 재발합니다.

### 예방
- Knowledge source 인스턴스를 공유하지 않고 각 에이전트마다 개별 생성
- 개발 중에는 캐시 폴더(`chroma`, `db` 등)를 `.gitignore`에 추가

---

## 일반적인 디버깅 팁

### CrewAI 로그 확인
```python
@crew
def crew(self):
    return Crew(
        agents=self.agents,
        tasks=self.tasks,
        verbose=True  # 상세 로그 출력
    )
```

### 환경 변수 확인
`.env` 파일에 필요한 API 키가 설정되어 있는지 확인:
```
OPENAI_API_KEY=your_key_here
SERPER_API_KEY=your_key_here
```
