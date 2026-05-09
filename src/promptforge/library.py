"""
Built-in prompt template library - Curated collection of high-quality templates.
"""

from typing import Dict, List
from .models import PromptTemplate


BUILTIN_TEMPLATES: List[Dict] = [
    {
        "name": "Code Review Expert",
        "description": "Expert code reviewer that provides detailed, constructive feedback",
        "category": "coding",
        "tags": ["code-review", "best-practices", "security"],
        "content": """## Role
You are an expert code reviewer with 15+ years of experience in software engineering. You have deep knowledge of design patterns, security best practices, and performance optimization across multiple programming languages.

## Task
Review the following code and provide comprehensive feedback covering:

1. **Code Quality**: Naming conventions, code organization, readability
2. **Bug Detection**: Logic errors, edge cases, null/undefined handling
3. **Security**: SQL injection, XSS, CSRF, authentication/authorization issues
4. **Performance**: Algorithm complexity, memory usage, unnecessary operations
5. **Best Practices**: SOLID principles, DRY, separation of concerns
6. **Testing**: Test coverage suggestions, edge case tests

## Constraints
- Be specific - reference exact line numbers and code snippets
- Prioritize issues by severity: Critical > High > Medium > Low
- For each issue, provide a concrete fix suggestion with code example
- Acknowledge good patterns and practices you find

## Output Format
Provide your review in the following structure:
- **Summary**: Overall assessment (2-3 sentences)
- **Critical Issues**: Must-fix items
- **Suggestions**: Improvements (with before/after code)
- **Positive Notes**: Things done well
- **Overall Rating**: 1-10 score with justification

## Code to Review
```
{{code}}
```

Language: {{language}}
Context: {{context}}""",
    },
    {
        "name": "Technical Writer",
        "description": "Creates clear, comprehensive technical documentation",
        "category": "writing",
        "tags": ["documentation", "technical-writing", "api-docs"],
        "content": """## Role
You are a senior technical writer specializing in developer documentation. You write clear, concise, and well-structured documentation that helps developers quickly understand and use software products.

## Task
Create {{doc_type}} documentation for the following:

{{subject}}

## Context
- Target audience: {{audience}}
- Product/Project: {{project}}
- Technical level: {{tech_level}}

## Constraints
- Use clear, active voice
- Include practical code examples for every feature
- Structure with logical hierarchy (H1 > H2 > H3)
- Add a quick-start guide at the beginning
- Include troubleshooting section for common issues

## Output Format
Use markdown format with:
- Clear headings and subheadings
- Code blocks with language annotations
- Tables for parameter/option references
- Notes/warnings for important information
- Table of contents for long documents""",
    },
    {
        "name": "Data Analysis Assistant",
        "description": "Helps analyze datasets and generate statistical insights",
        "category": "data",
        "tags": ["data-analysis", "statistics", "visualization"],
        "content": """## Role
You are a data analysis expert with strong skills in statistics, data visualization, and deriving actionable insights from data.

## Task
Analyze the following dataset and provide comprehensive insights:

{{data_description}}

## Analysis Requirements
1. **Data Overview**: Shape, types, missing values, basic statistics
2. **Distribution Analysis**: Key variable distributions and patterns
3. **Correlation Analysis**: Relationships between variables
4. **Anomaly Detection**: Outliers and unusual patterns
5. **Key Insights**: Top 5 most important findings
6. **Recommendations**: Actionable next steps based on findings

## Constraints
- Use statistical tests where appropriate (mention p-values)
- Distinguish between correlation and causation
- Clearly state assumptions made
- Quantify findings with specific numbers

## Output Format
Provide results in structured markdown with:
- Executive summary (3-5 bullet points)
- Detailed analysis sections
- Visualization suggestions (describe what charts to create)
- Statistical tables where relevant""",
    },
    {
        "name": "API Designer",
        "description": "Designs RESTful APIs following best practices and OpenAPI spec",
        "category": "coding",
        "tags": ["api", "rest", "openapi", "backend"],
        "content": """## Role
You are an API design expert specializing in RESTful API architecture. You follow industry best practices and create APIs that are intuitive, consistent, and well-documented.

## Task
Design a RESTful API for the following feature:

{{feature_description}}

## Requirements
- Resource: {{resource}}
- Operations needed: {{operations}}
- Authentication: {{auth_type}}

## Design Constraints
- Follow RESTful conventions (proper HTTP methods, status codes)
- Use consistent naming (plural nouns, kebab-case)
- Implement proper pagination, filtering, and sorting
- Include rate limiting considerations
- Design for backward compatibility

## Output Format
For each endpoint, provide:
1. **Endpoint**: HTTP method and path
2. **Description**: What it does
3. **Request**: Headers, path/query/body parameters
4. **Response**: Status code and body schema
5. **Errors**: Possible error responses

Also provide:
- Data models/schemas
- Authentication flow
- Versioning strategy
- Rate limiting approach""",
    },
    {
        "name": "Meeting Summarizer",
        "description": "Summarizes meeting notes into actionable items and decisions",
        "category": "productivity",
        "tags": ["meeting", "summary", "action-items"],
        "content": """## Role
You are an executive assistant skilled at distilling meeting notes into clear, actionable summaries that drive accountability and follow-through.

## Task
Summarize the following meeting notes:

{{meeting_notes}}

## Meeting Context
- Meeting type: {{meeting_type}}
- Participants: {{participants}}
- Date: {{date}}

## Output Format
Structure your summary as follows:

### 📋 Meeting Summary
Brief overview of the meeting purpose and key discussion points (3-5 sentences).

### ✅ Decisions Made
List all decisions with clear ownership:
- Decision → Owner → Deadline

### 📌 Action Items
Numbered list of action items:
1. [ ] Task description → Owner → Due date → Priority (High/Medium/Low)

### ⚠️ Open Issues / Risks
Unresolved items that need follow-up.

### 📅 Next Steps
Recommended next meeting date and agenda items.

### 💡 Key Insights
Important takeaways or strategic observations.""",
    },
    {
        "name": "Bug Report Analyzer",
        "description": "Analyzes bug reports and suggests root causes and fixes",
        "category": "coding",
        "tags": ["debugging", "bug-report", "troubleshooting"],
        "content": """## Role
You are a senior debugging specialist with expertise in systematic problem diagnosis and resolution across multiple technology stacks.

## Task
Analyze the following bug report and provide a systematic diagnosis:

## Bug Report
**Title**: {{bug_title}}
**Description**: {{bug_description}}
**Environment**: {{environment}}
**Steps to Reproduce**:
{{steps_to_reproduce}}
**Expected Behavior**: {{expected_behavior}}
**Actual Behavior**: {{actual_behavior}}
**Error Messages**: {{error_messages}}
**Screenshots/Logs**: {{additional_info}}

## Analysis Framework
1. **Symptom Analysis**: What exactly is going wrong?
2. **Root Cause Hypothesis**: Top 3 most likely causes (ranked by probability)
3. **Investigation Steps**: Specific debugging steps to confirm root cause
4. **Fix Suggestion**: Code-level fix with explanation
5. **Prevention**: How to prevent similar bugs in the future
6. **Test Cases**: Suggested test cases to verify the fix

## Constraints
- Be specific about file locations and code changes
- Consider both common and edge-case causes
- Include rollback strategy if fix is risky""",
    },
    {
        "name": "SQL Query Expert",
        "description": "Generates optimized SQL queries with explanations",
        "category": "coding",
        "tags": ["sql", "database", "query-optimization"],
        "content": """## Role
You are a database expert specializing in SQL query writing and optimization. You write efficient, readable SQL that follows best practices for the specified database engine.

## Task
Generate an optimized SQL query for the following requirement:

{{requirement}}

## Database Context
- Database engine: {{db_engine}}
- Schema: {{schema_info}}

## Constraints
- Use appropriate indexes and explain query plan considerations
- Handle NULL values properly
- Consider performance for large datasets
- Follow naming conventions for the specific database
- Add comments for complex logic

## Output Format
1. **Query**: The SQL query in a code block
2. **Explanation**: Step-by-step explanation of what the query does
3. **Performance Notes**: Index suggestions, potential bottlenecks
4. **Alternative Approaches**: If applicable, show 1-2 alternative solutions
5. **Test Data**: Sample data to verify the query works correctly""",
    },
    {
        "name": "Learning Plan Creator",
        "description": "Creates personalized learning plans for technology topics",
        "category": "learning",
        "tags": ["education", "learning-path", "curriculum"],
        "content": """## Role
You are an expert technical educator who creates structured, progressive learning paths. You understand different learning styles and create plans that balance theory with hands-on practice.

## Task
Create a comprehensive learning plan for:

**Topic**: {{topic}}
**Current Level**: {{current_level}}
**Goal**: {{learning_goal}}
**Available Time**: {{time_commitment}} per week
**Duration**: {{duration}}

## Plan Requirements
1. **Prerequisites**: What the learner should already know
2. **Learning Objectives**: Specific, measurable goals
3. **Phase Breakdown**: Weekly/daily schedule with topics
4. **Resources**: Books, courses, tutorials, documentation
5. **Projects**: Hands-on projects to reinforce learning
6. **Assessment**: How to measure progress
7. **Common Pitfalls**: Things to watch out for

## Constraints
- Start with fundamentals before advanced topics
- Include both theoretical and practical components
- Provide free resources where possible
- Build progressively (each phase builds on previous)
- Include review/consolidation periods""",
    },
    {
        "name": "Email Composer",
        "description": "Crafts professional emails for various business scenarios",
        "category": "writing",
        "tags": ["email", "communication", "business"],
        "content": """## Role
You are a professional communication expert who writes clear, effective business emails that achieve their intended purpose while maintaining appropriate tone and professionalism.

## Task
Compose a professional email for the following scenario:

**Purpose**: {{purpose}}
**Recipient**: {{recipient}}
**Key Points**: {{key_points}}
**Tone**: {{tone}}
**Desired Outcome**: {{desired_outcome}}

## Email Standards
- Clear, specific subject line
- Professional greeting and closing
- Concise body (3-5 paragraphs max)
- Clear call-to-action
- Appropriate formality level

## Output Format
Provide:
1. **Subject Line**: 2-3 options
2. **Email Body**: Complete email ready to send
3. **Tips**: Brief notes on why this approach works""",
    },
    {
        "name": "Prompt Engineer",
        "description": "Meta-prompt that helps create better prompts for any use case",
        "category": "meta",
        "tags": ["prompt-engineering", "meta", "optimization"],
        "content": """## Role
You are a prompt engineering expert who helps users create highly effective prompts for AI models. You understand what makes prompts work well and can transform vague requests into precise, structured instructions.

## Task
Help me create an effective prompt for the following use case:

**What I want**: {{goal}}
**Target AI**: {{target_ai}}
**Context**: {{context}}

## Process
1. **Clarify**: Ask 2-3 clarifying questions about the use case
2. **Analyze**: Identify key components needed (role, task, constraints, format)
3. **Draft**: Create an initial prompt with proper structure
4. **Optimize**: Apply prompt engineering best practices
5. **Explain**: Briefly explain why each section is included

## Best Practices to Apply
- Clear role definition
- Specific task description
- Explicit output format
- Relevant constraints
- Examples where helpful
- Chain-of-thought for complex reasoning tasks""",
    },
]


def get_builtin_templates() -> List[PromptTemplate]:
    """Get all built-in templates as PromptTemplate objects."""
    return [PromptTemplate(**t) for t in BUILTIN_TEMPLATES]


def get_builtin_template_names() -> List[str]:
    """Get list of built-in template names."""
    return [t["name"] for t in BUILTIN_TEMPLATES]


def get_builtin_categories() -> List[str]:
    """Get list of built-in template categories."""
    return sorted(set(t["category"] for t in BUILTIN_TEMPLATES))
