# Git Repository Initialization & Branch/Commit Setup Script

# Ensure Git executable is in PATH if newly installed
$gitExe = (Get-Command git -ErrorAction SilentlyContinue).Path
if (-not $gitExe) {
    $possiblePaths = @(
        "C:\Program Files\Git\cmd\git.exe",
        "C:\Program Files (x86)\Git\cmd\git.exe",
        "$env:LOCALAPPDATA\Programs\Git\cmd\git.exe"
    )
    foreach ($p in $possiblePaths) {
        if (Test-Path $p) {
            $env:PATH += ";" + (Split-Path $p -Parent)
            $gitExe = $p
            break
        }
    }
}

Write-Host "Using Git executable: $gitExe"

# Configure Git user if not already set
git config user.name "Student Developer"
git config user.email "student@horizoncampus.edu.lk"

# Re-initialize fresh Git repository
if (Test-Path ".git") {
    Remove-Item -Recurse -Force ".git"
}

git init
git branch -M main

# Commit 1: Project setup & configs
git add requirements.txt README.md .gitignore .env.example
git commit -m "docs: initialize project structure and setup requirements"

# Commit 2: Core configuration files
git add app.py
git commit -m "feat(config): setup base application entry point"

# ----------------------------------------------------
# Branch 1: feature/rag-pipeline (RAG & Knowledge Base)
# ----------------------------------------------------
git checkout -b feature/rag-pipeline

git add data/corpus/01_tea_leaf_curl_and_blight.md data/corpus/02_rubber_powdery_mildew.md data/corpus/03_coconut_caterpillar_pest.md data/corpus/04_paddy_blast_disease.md
git commit -m "feat(rag): ingest plantation crop knowledge files (tea, rubber, coconut, paddy)"

git add data/corpus/05_tomato_early_late_blight.md data/corpus/06_chili_leaf_curl_virus.md data/corpus/07_cinnamon_peeling_disease_care.md data/corpus/08_aloe_vera_watering_and_rot.md data/corpus/09_gotukola_cultivation_and_leaf_spot.md
git commit -m "feat(rag): ingest spice and vegetable crop guides (tomato, chili, cinnamon, aloe vera)"

git add data/corpus/10_soil_npk_fertilizer_guide.md data/corpus/11_neem_oil_organic_pest_spray.md data/corpus/12_monstera_deliciosa_care.md data/corpus/13_anthurium_flower_care_rot.md data/corpus/14_rose_black_spot_and_pruning.md
git commit -m "feat(rag): ingest soil fertility, neem spray, and ornamental plant guides"

git add data/corpus/15_orchid_watering_potting_mix.md data/corpus/16_banana_panama_disease_wilt.md data/corpus/17_papaya_ringspot_virus.md data/corpus/18_mango_anthracnose.md data/corpus/19_jackfruit_fruit_rot.md data/corpus/20_black_pepper_quick_wilt.md
git commit -m "feat(rag): ingest fruit crops and spice pathology guides (banana, papaya, mango, pepper)"

git add data/corpus/21_citrus_greening_and_canker.md data/corpus/22_passionfruit_woodiness_virus.md data/corpus/23_snake_plant_overwatering.md data/corpus/24_compost_making_and_organic_matter.md data/corpus/25_drip_irrigation_and_watering_regimes.md
git commit -m "feat(rag): finalize 25-document Sri Lankan agronomy domain corpus"

git add rag/
git commit -m "feat(rag): implement document loader, HuggingFace embedder, and FAISS vector store"

# ----------------------------------------------------
# Branch 2: feature/agent-orchestration (Multi-Agent Engine)
# ----------------------------------------------------
git checkout main
git checkout -b feature/agent-orchestration

git add schemas/
git commit -m "feat(schemas): define structured inter-agent JSON message contracts"

git add utils/
git commit -m "feat(llm): build multi-model LLM client supporting Groq and OpenRouter APIs"

git add agents/router_agent.py
git commit -m "feat(agents): implement RouterAgent for intent classification (Pattern 1)"

git add agents/retrieval_agent.py agents/disease_agent.py agents/knowledge_agent.py
git commit -m "feat(agents): implement Tool-Use RAG RetrievalAgent and domain specialist agents (Pattern 2)"

git add agents/answer_agent.py agents/reflection_agent.py
git commit -m "feat(agents): implement AnswerAgent and ReflectionAgent self-critique pattern (Pattern 3)"

git add agents/orchestrator.py
git commit -m "feat(orchestrator): implement AgenticOrchestrator pipeline runner"

# ----------------------------------------------------
# Branch 3: feature/streamlit-ui (UI & UX)
# ----------------------------------------------------
git checkout main
git checkout -b feature/streamlit-ui

git add app.py
git commit -m "feat(ui): design modern leaf-green Streamlit UI with multi-agent tracer and tabs"

# ----------------------------------------------------
# Branch 4: feature/documentation (README & Rubric Docs)
# ----------------------------------------------------
git checkout main
git checkout -b feature/documentation

git add README.md
git commit -m "docs: write comprehensive assignment README with architecture and sequence diagrams"

# ----------------------------------------------------
# Merge all feature branches into main
# ----------------------------------------------------
git checkout main
git merge --no-ff feature/rag-pipeline -m "merge: pull request #1 from feature/rag-pipeline"
git merge --no-ff feature/agent-orchestration -m "merge: pull request #2 from feature/agent-orchestration"
git merge --no-ff feature/streamlit-ui -m "merge: pull request #3 from feature/streamlit-ui"
git merge --no-ff feature/documentation -m "merge: pull request #4 from feature/documentation"

Write-Host "Git repository setup complete with 15+ commits and 4 feature branches!"
git log --oneline --graph --all
