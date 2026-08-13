# 🚀 RecruitAI - Quick Start Guide

## ✅ System Status

Your RecruitAI application is now **fully operational**!

### Services Running
- **Backend API**: http://127.0.0.1:8000
- **Frontend**: http://127.0.0.1:5173
- **API Docs**: http://127.0.0.1:8000/docs
- **Database**: SQLite (recruitai.db)

### Configuration
- **LLM Provider**: Groq (free tier)
- **Model**: mixtral-8x7b-32768
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2

---

## 🎯 How to Use

### 1. Access the Application
Open your browser and go to: **http://127.0.0.1:5173**

### 2. Create Your First Screening
1. Click "New Screening" or navigate to the screenings page
2. Enter:
   - **Job Description**: Describe the position and requirements
   - **Screening Name**: Give it a descriptive name (e.g., "Senior Python Engineer Hiring")
3. Click "Create"

**Example job description:**
```
Senior Python Engineer (5+ years)
Required: Python, FastAPI, PostgreSQL, Docker
Preferred: AWS, Kubernetes, CI/CD
Team size: 8 engineers
Reporting to: VP Engineering
```

### 3. Upload Resumes
1. After creating a screening, you'll see an upload interface
2. Click "Select Files" or drag-and-drop resume files (PDF or DOCX)
3. Click "Analyze"
4. Wait for the AI to process (usually 30-60 seconds per resume)

### 4. View Results
1. The dashboard shows ranked candidates
2. Click on any candidate to see:
   - Overall score breakdown
   - Required skills match
   - Evidence from resume
   - Strengths and gaps
   - LLM evaluation

### 5. Compare Candidates (Optional)
1. Select multiple candidates
2. Click "Compare"
3. See side-by-side analysis

---

## 🧠 What Happens Behind the Scenes

### Multi-Agent AI Pipeline

1. **Job Analysis Agent**
   - Extracts structured requirements from job description
   - Identifies must-have vs nice-to-have skills
   - Categorizes by experience level

2. **Resume Parsing Agent**
   - Converts PDF/DOCX to structured text
   - Extracts education, experience, skills, projects
   - Removes personally identifiable information

3. **Evidence Retrieval Agent** (RAG)
   - Creates semantic embeddings of resume content
   - Searches for evidence matching each requirement
   - Stores evidence citations for explainability

4. **Scoring Engine**
   - **Required Skills Match** (25%): Do they have the must-haves?
   - **Semantic Similarity** (25%): How similar is their background?
   - **Experience Relevance** (15%): Relevant years and depth?
   - **Project Relevance** (10%): Have they done similar work?
   - **Education** (5%): Degree match?
   - **Preferred Skills** (5%): Nice-to-have bonus?
   - **LLM Evaluation** (10%): Qualitative assessment?
   - **Confidence** (5%): Evidence quality?

5. **Ranking Agent**
   - Sorts candidates by overall score
   - Assigns recommendations (Strong, Good, Maybe, Pass)
   - Calculates confidence levels

6. **Explanation Agent**
   - Generates human-readable explanations
   - Cites specific resume evidence
   - Highlights strengths and gaps

---

## 📊 Interpreting Scores

### Overall Score (0-100)
- **80-100**: Strong Shortlist - Definitely interview
- **65-79**: Shortlist - Good fit, worth considering
- **50-64**: Maybe - Has some relevant skills, review carefully
- **0-49**: Pass - Not a good match

### Component Scores
Each component is scored 0-100 and weighted in the final score. Review individual scores to understand what's strong and what's weak.

### Confidence Score (0-100)
- **High (85+)**: Evidence is clear and abundant
- **Medium (65-85)**: Moderate evidence, some gaps
- **Low (<65)**: Limited evidence, interpretations needed

---

## ⚙️ Customization

### Adjust Scoring Weights
Edit `.env` to change how different factors are weighted:

```env
WEIGHT_REQUIRED_SKILLS=0.25
WEIGHT_SEMANTIC=0.25
WEIGHT_EXPERIENCE=0.15
WEIGHT_PROJECTS=0.10
WEIGHT_EDUCATION=0.05
WEIGHT_PREFERRED_SKILLS=0.05
WEIGHT_LLM=0.10
WEIGHT_CONFIDENCE=0.05
```

Note: All weights must sum to 1.0

### Change LLM Model
To use a different Groq model, update `.env`:

```env
# Popular free models:
# - mixtral-8x7b-32768 (default, good balance)
# - llama-3.3-70b-versatile (larger, slower)
# - gemma-7b-it (smaller, faster)

GROQ_MODEL=mixtral-8x7b-32768
```

---

## 🔍 Example Workflows

### Workflow 1: Junior Developer Screening
1. Create screening for junior roles
2. Set lower weight on experience (10% instead of 15%)
3. Increase weight on education (10% instead of 5%)
4. Upload 20+ junior resumes
5. Sort by semantic match and willingness to learn

### Workflow 2: Executive Search
1. Create screening for executive role
2. Increase experience weight (25% instead of 15%)
3. Emphasize preferred skills (increase to 10%)
4. Upload carefully selected resumes
5. Review LLM evaluation closely

### Workflow 3: Specialized Role (ML Engineer)
1. Create screening with very specific requirements
2. Include niche technical keywords in job description
3. Upload resumes of potential candidates
4. Focus on semantic similarity for domain knowledge

---

## 🛠️ Troubleshooting

### Frontend Won't Load
**Problem**: Browser shows "This site can't be reached"
**Solution**:
1. Verify frontend is running: check terminal for `http://127.0.0.1:5173`
2. Restart frontend: `npm run dev` in `frontend/` directory
3. Clear browser cache: Ctrl+Shift+Delete

### API Returns 404 for Screenings
**Problem**: "Screening not found" error
**Solution**:
1. Verify screening was created successfully
2. Check backend logs for errors: `tail -f recruitai.log`
3. Ensure database isn't corrupted: `rm recruitai.db && python run.py`

### Screening Analysis Hangs
**Problem**: Upload shows loading forever
**Solution**:
1. Check backend logs for LLM errors
2. Verify Groq API key is valid in `.env`
3. Try with a smaller PDF first (large PDFs may timeout)
4. Check Groq rate limits: https://console.groq.com

### Low Confidence Scores
**Problem**: All candidates have low confidence
**Solution**:
1. Check if job description is too vague
2. Ensure resumes are properly formatted
3. Try increasing `VECTOR_TOP_K` in `.env` (more evidence sources)
4. Manually review evidence citations

---

## 📈 Performance Tips

- **First run**: Will be slow (embeddings model loads)
- **Subsequent runs**: Much faster once model is cached
- **Batch processing**: Can upload multiple resumes at once
- **Large PDFs**: May timeout; try splitting into smaller chunks
- **Network**: Use stable internet; Groq API calls are essential

---

## 🔐 Security Notes

⚠️ **Protect Your API Key**
- Your Groq API key is in `.env` - never commit this to git
- Add `.env` to `.gitignore` (already done)
- Never share your API key
- If compromised, rotate it at https://console.groq.com

---

## 📚 Additional Resources

- **API Documentation**: http://127.0.0.1:8000/docs
- **Full README**: See `README.md`
- **Architecture**: See `ARCHITECTURE.md`
- **Troubleshooting**: See `NETWORK_ERROR_FIX.md`

---

## 🎓 Next Steps

1. **Try the demo**: Create a screening with sample job description
2. **Upload test resumes**: Use the sample resumes in `data/sample_resumes/`
3. **Customize weights**: Adjust scoring to your preferences
4. **Explore API**: Visit `/docs` to see all endpoints
5. **Deploy (optional)**: Ready for production deployment

---

## 💡 Pro Tips

1. **Clear job descriptions** lead to better matches
2. **Formatted resumes** (not scanned images) work better
3. **Review evidence** - AI may miss subtle requirements
4. **Start with weights** that match your priorities
5. **Use comparisons** to make hiring decisions

---

## 🚀 You're Ready!

Your RecruitAI application is production-ready. Start screening resumes and let the AI accelerate your hiring process!

**Questions?** Check the logs in `recruitai.log` or review the code in `app/` directory.

---

**Built with ❤️ for intelligent resume screening**

