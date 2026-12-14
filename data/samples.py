"""Synthetic demo resume and job description. No real personal data."""

SAMPLE_RESUME = """
Alex Rivera
Backend Software Engineer
alex.rivera.example@email.com | Remote

Summary
Software engineer with 5 years of experience building Python services,
data pipelines, and cloud APIs. Comfortable owning features from design
through production support.

Experience
Backend Engineer | Northline Systems | 2021 – Present
- Designed and shipped FastAPI microservices handling order events on AWS
- Introduced Kafka consumers that cut peak processing lag by about 40%
- Containerized services with Docker and deployed on Kubernetes
- Added unit testing and CI/CD checks that caught regressions earlier
- Improved REST API p95 latency with caching in Redis and query tuning in PostgreSQL
- Set up basic monitoring dashboards and on-call runbooks

Software Developer | Bright Harbor Retail | 2019 – 2021
- Built internal tools in Python and SQL for inventory reconciliation
- Migrated a batch job to a scheduled pipeline and documented the runbook
- Collaborated with product and support using Agile ceremonies

Skills
Python, FastAPI, AWS, Docker, Kubernetes, Kafka, PostgreSQL, Redis, SQL,
REST APIs, microservices, Git, Linux, unit testing, CI/CD, monitoring

Projects
- Event inbox service: durable retries, dead-letter queue, OpenAPI docs
- Resume keyword helper (personal): TF-IDF overlap score for job postings

Education
B.S. in Computer Science, State University, 2019
"""

SAMPLE_JOB = """
Python Backend Engineer

About the role
We are hiring a backend engineer to build reliable APIs and event-driven
services for our commerce platform. You will work with product and data
teams, own services in production, and help us scale order processing.

Responsibilities
- Design and implement REST APIs with Python and FastAPI
- Build and operate Kafka-based pipelines for order and inventory events
- Deploy containerized services with Docker and Kubernetes on AWS
- Model data in PostgreSQL and use Redis where caching helps
- Write unit tests and keep CI/CD green
- Improve observability with practical monitoring and clear alerts
- Participate in design reviews and on-call rotations

Requirements
- Strong Python experience in production services
- Hands-on FastAPI (or similar web framework) and REST API design
- Experience with AWS, Docker, and Kubernetes
- Working knowledge of Kafka, PostgreSQL, and SQL
- Comfort with Git, Linux, and Agile team delivery
- Clear written communication and solid problem solving

Nice to have
- Microservices patterns, GenAI integration, Terraform, Elasticsearch
"""

# Extra pairs used only by the offline evaluation script.
EVAL_PAIRS = [
    {
        "name": "backend_strong",
        "resume": SAMPLE_RESUME,
        "job": SAMPLE_JOB,
        "expect": "high",
    },
    {
        "name": "backend_partial",
        "resume": """
Jordan Lee — Full Stack Developer
Summary: 3 years building web apps with JavaScript, React, and Node.js APIs.
Experience
- Shipped React dashboards and Node.js REST APIs for internal tools
- Used PostgreSQL and Docker in staging environments on AWS
- Basic CI/CD pipeline with GitHub Actions and unit testing on critical paths
- Worked in Agile sprints with clear written communication to stakeholders
Skills: JavaScript, React, Node.js, PostgreSQL, Docker, AWS, Git, Linux, HTML, CSS, CI/CD
Education: B.S. Information Systems, 2021
""",
        "job": SAMPLE_JOB,
        "expect": "mid",
    },
    {
        "name": "unrelated_low",
        "resume": """
Sam Patel — Store Supervisor
Summary: Retail lead focused on customer experience and shift planning.
Experience
- Managed a team of 12 associates
- Improved schedule coverage and reduced overtime
- Used Excel for weekly inventory reports
Skills: leadership, communication, Excel, customer service
Education: Associate degree, 2018
""",
        "job": SAMPLE_JOB,
        "expect": "low",
    },
    {
        "name": "data_adjacent",
        "resume": """
Riley Chen — Data Engineer
Summary: Built ETL jobs and analytics tables for 4 years.
Experience
- Python and SQL pipelines with Airflow
- Spark jobs on large clickstream sets
- AWS data lakes and PostgreSQL warehouses
- Unit testing for transformation logic
Skills: Python, SQL, Airflow, Spark, AWS, PostgreSQL, Docker, Git, ETL
Education: M.S. Data Science, 2020
""",
        "job": SAMPLE_JOB,
        "expect": "mid",
    },
]
