import asyncio
import random
import re
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod

import httpx
from bs4 import BeautifulSoup
from app.core.config import settings
from app.core.logging_config import logger


# ─────────────────────────────────────────────
# Mock Data – ensures app works even without live scraping
# ─────────────────────────────────────────────

MOCK_JOBS_TEMPLATE = [
    {
        "company_name": "Stripe",
        "job_title": "{role}",
        "location": "{location}",
        "short_description": "Join Stripe to build global financial infrastructure. We're looking for a talented {role} to help scale our platform to millions of users worldwide.",
        "full_description": """About Stripe\nStripe is a financial infrastructure platform for businesses. Millions of companies—from the world's largest enterprises to startups—use Stripe to accept payments, grow their revenue, and accelerate new business opportunities.\n\nRole Overview\nAs a {role} at Stripe, you will design, implement, and maintain scalable backend systems that power financial products used by millions worldwide.\n\nResponsibilities\n• Design and build high-performance, scalable distributed systems\n• Write clean, testable code with excellent documentation\n• Collaborate with cross-functional teams to define features\n• Participate in code reviews and technical design discussions\n• Debug production issues across services and levels of the stack\n\nRequirements\n• 3+ years of experience in software engineering\n• Proficiency in Python, Go, or Java\n• Experience with distributed systems and microservices\n• Strong understanding of SQL and NoSQL databases\n• Experience with cloud platforms (AWS, GCP, or Azure)\n• Excellent problem-solving skills\n\nNice to Have\n• Experience with Kubernetes and Docker\n• Knowledge of financial systems and payment processing\n• Experience with React or other modern frontend frameworks\n\nBenefits\n• Competitive salary and equity\n• Health, dental, and vision insurance\n• Remote-friendly environment\n• Learning and development budget""",
        "source": "wellfound",
        "apply_url": "https://stripe.com/jobs",
        "salary_range": "$150,000 - $220,000",
        "job_type": "Full-time",
    },
    {
        "company_name": "Airbnb",
        "job_title": "Senior {role}",
        "location": "{location}",
        "short_description": "Airbnb is looking for a Senior {role} to help build the future of travel. You'll work on systems that connect millions of hosts and guests.",
        "full_description": """About Airbnb\nAirbnb's mission is to create a world where anyone can belong anywhere. We're a community built on connection and belonging.\n\nWhat You'll Do\n• Build and maintain core platform services used by 100M+ users\n• Design APIs and data models for new features\n• Lead technical initiatives and mentor junior engineers\n• Drive engineering best practices across teams\n• Collaborate with product managers and designers\n\nRequired Skills\n• 5+ years of software engineering experience\n• Expert-level Python or JavaScript/TypeScript\n• Strong knowledge of React and modern frontend practices\n• Experience with PostgreSQL, Redis, and Elasticsearch\n• Familiarity with Docker and Kubernetes\n• Proven ability to lead projects end-to-end\n\nPreferred Qualifications\n• Experience building consumer-facing products at scale\n• Knowledge of machine learning and recommendation systems\n• Open-source contributions\n\nWe Offer\n• Competitive compensation package\n• Equity in Airbnb\n• Travel credits and employee discounts\n• Flexible remote work policy""",
        "source": "indeed",
        "apply_url": "https://careers.airbnb.com",
        "salary_range": "$170,000 - $240,000",
        "job_type": "Full-time",
    },
    {
        "company_name": "OpenAI",
        "job_title": "{role} - AI Platform",
        "location": "{location}",
        "short_description": "OpenAI is seeking a {role} to help build safe and beneficial AI systems that push the frontier of machine intelligence.",
        "full_description": """About OpenAI\nOpenAI's mission is to ensure that artificial general intelligence benefits all of humanity.\n\nThe Role\nWe're looking for a {role} to join our AI Platform team. You'll work alongside world-class researchers and engineers building the next generation of AI systems.\n\nKey Responsibilities\n• Develop infrastructure for training and deploying large-scale AI models\n• Build tools and platforms that accelerate AI research\n• Optimize system performance for large distributed workloads\n• Implement monitoring, logging, and reliability systems\n• Contribute to safety and alignment research infrastructure\n\nRequired Experience\n• 4+ years of relevant engineering experience\n• Proficiency in Python and systems programming\n• Experience with machine learning frameworks (PyTorch, TensorFlow)\n• Strong background in distributed computing\n• Experience with GPU infrastructure and optimization\n\nBonus Points\n• Research publications in ML or systems\n• Experience with CUDA programming\n• Knowledge of reinforcement learning\n\nCompensation\n• Market-leading salary and equity\n• Full benefits package\n• Access to cutting-edge AI tools and research""",
        "source": "mock_linkedin",
        "apply_url": "https://openai.com/careers",
        "salary_range": "$200,000 - $300,000",
        "job_type": "Full-time",
    },
    {
        "company_name": "Shopify",
        "job_title": "{role} - Commerce",
        "location": "{location}",
        "short_description": "Shopify is empowering entrepreneurs. We need a {role} to build the commerce platform that powers over 1.7 million businesses.",
        "full_description": """About Shopify\nShopify is on a mission to make commerce better for everyone. We help businesses of all sizes sell online and in person.\n\nYour Impact\nAs a {role}, you'll work on products used by millions of merchants worldwide. Your work will directly impact small businesses and entrepreneurs globally.\n\nWhat You'll Build\n• Scalable APIs and services for merchant operations\n• Real-time data processing pipelines\n• Developer tools and platform integrations\n• Mobile-first web experiences\n• Payment and checkout optimization systems\n\nSkills We Look For\n• 3+ years engineering experience\n• Strong proficiency in Ruby, Python, or Go\n• Experience with GraphQL and REST APIs\n• Knowledge of React and TypeScript\n• Database design expertise (MySQL, PostgreSQL)\n• Understanding of caching strategies\n\nWould Be Great\n• E-commerce domain knowledge\n• Experience with event-driven architectures\n• Knowledge of internationalization and localization\n\nPerks\n• Remote-first company\n• Flexible work arrangements\n• Professional development fund\n• Stock options""",
        "source": "wellfound",
        "apply_url": "https://www.shopify.com/careers",
        "salary_range": "$130,000 - $190,000",
        "job_type": "Full-time",
    },
    {
        "company_name": "Figma",
        "job_title": "{role}",
        "location": "{location}",
        "short_description": "Figma is building the future of design tools. Join us as a {role} to work on collaborative software used by millions of designers.",
        "full_description": """About Figma\nFigma is the collaborative interface design tool. We build products that help teams create, test, and ship better designs together.\n\nAbout the Role\nWe're seeking a {role} to work on our core product. You'll be working on deeply technical problems at the intersection of real-time collaboration and design tooling.\n\nResponsibilities\n• Build high-performance, real-time collaborative features\n• Work on our WebAssembly-based rendering engine\n• Develop and maintain critical platform infrastructure\n• Contribute to our design system and component library\n• Participate in product planning and design reviews\n\nRequired Qualifications\n• 3+ years of software engineering experience\n• Deep expertise in JavaScript/TypeScript\n• Experience with WebGL, Canvas, or SVG rendering\n• Understanding of real-time systems and CRDTs\n• Strong computer science fundamentals\n\nNice to Have\n• Experience with Rust or C++\n• Background in graphics programming\n• Design sensibility and UX awareness\n• Experience with WebAssembly\n\nWhat We Offer\n• Competitive salary and equity\n• Flexible remote/hybrid work\n• Top-tier health benefits\n• Home office stipend""",
        "source": "indeed",
        "apply_url": "https://www.figma.com/careers",
        "salary_range": "$160,000 - $230,000",
        "job_type": "Full-time",
    },
    {
        "company_name": "Notion",
        "job_title": "{role} - Growth",
        "location": "{location}",
        "short_description": "Notion is looking for a {role} on the Growth team to help bring our all-in-one workspace to millions more people worldwide.",
        "full_description": """About Notion\nNotion is on a mission to make software toolmaking ubiquitous. We build an all-in-one workspace that enables individuals and teams to think, organize, and collaborate.\n\nGrowth Team\nThe Growth team at Notion is responsible for helping users get value from Notion faster and enabling the organization to grow sustainably. We work on everything from onboarding to retention to viral growth loops.\n\nWhat You'll Do\n• Build A/B testing infrastructure and experimentation platforms\n• Develop data pipelines and analytics dashboards\n• Create growth features that help users discover value\n• Implement viral mechanics and referral systems\n• Analyze user behavior and product metrics\n\nRequired Skills\n• 4+ years of engineering experience\n• Strong Python and SQL skills\n• Experience with data analysis and experimentation\n• Proficiency in React and TypeScript\n• Knowledge of analytics tools (Amplitude, Mixpanel)\n\nGrowth Mindset\n• Data-driven decision making\n• Rapid prototyping and iteration\n• Customer empathy\n• Cross-functional collaboration""",
        "source": "mock_linkedin",
        "apply_url": "https://www.notion.so/careers",
        "salary_range": "$140,000 - $200,000",
        "job_type": "Full-time",
    },
    {
        "company_name": "Vercel",
        "job_title": "Staff {role}",
        "location": "{location}",
        "short_description": "Vercel is seeking a Staff {role} to help build the platform that powers the modern web. Work on developer tools used by millions of teams.",
        "full_description": """About Vercel\nVercel is the platform for frontend developers, providing the speed and reliability innovators need to create at the moment of inspiration.\n\nThe Opportunity\nAs a Staff {role}, you'll be a technical leader driving major initiatives across our platform. You'll work at the cutting edge of web infrastructure.\n\nCore Responsibilities\n• Architect and lead implementation of major platform features\n• Mentor senior engineers and drive technical culture\n• Design APIs and systems for developer-facing products\n• Optimize for performance at massive scale\n• Contribute to technical direction and roadmap\n\nRequired Background\n• 7+ years of software engineering experience\n• Deep Node.js and TypeScript expertise\n• Experience with edge computing and CDN technologies\n• Strong knowledge of web performance optimization\n• Experience leading large engineering projects\n• Excellent communication and collaboration skills\n\nTech Stack\n• Next.js, React, Turborepo\n• Edge runtime (V8 isolates)\n• Kubernetes, AWS\n• Postgres, Redis\n\nWhat We Offer\n• Top-of-market compensation\n• Fully remote team\n• Equity package\n• Learning budget""",
        "source": "wellfound",
        "apply_url": "https://vercel.com/careers",
        "salary_range": "$220,000 - $320,000",
        "job_type": "Full-time",
    },
    {
        "company_name": "Databricks",
        "job_title": "{role} - Data Platform",
        "location": "{location}",
        "short_description": "Databricks is building the data + AI platform. Join as a {role} to work on Apache Spark, Delta Lake, and ML infrastructure.",
        "full_description": """About Databricks\nDatabricks is the Data + AI company. More than 10,000 organizations worldwide rely on the Databricks Lakehouse Platform to unify their data, analytics, and AI.\n\nData Platform Team\nYou'll join the team building the core data platform that processes exabytes of data for Fortune 500 companies every day.\n\nWhat You'll Work On\n• Apache Spark core engine and performance optimizations\n• Delta Lake open-source project\n• Distributed query optimization\n• Data pipeline orchestration\n• ML model serving infrastructure\n\nRequired Qualifications\n• 4+ years of software engineering experience\n• Strong Java or Scala expertise\n• Experience with distributed systems\n• Knowledge of Apache Spark or similar big data frameworks\n• Understanding of cloud storage systems (S3, ADLS, GCS)\n\nBonus Qualifications\n• Contributions to open-source projects\n• Experience with machine learning systems\n• Knowledge of database query planning\n• Publications in relevant areas\n\nBenefits\n• Competitive salary and RSUs\n• Medical, dental, and vision coverage\n• 401(k) with company match\n• Flexible PTO""",
        "source": "indeed",
        "apply_url": "https://databricks.com/company/careers",
        "salary_range": "$180,000 - $260,000",
        "job_type": "Full-time",
    },
]


# ─────────────────────────────────────────────
# Indian company templates (added to main pool)
# ─────────────────────────────────────────────

INDIAN_COMPANY_TEMPLATES = [
    {
        "company_name": "Infosys",
        "job_title": "{role}",
        "location": "{location}",
        "short_description": "Infosys is looking for a skilled {role} to join our digital services team. Work on global client projects and cutting-edge technology solutions.",
        "full_description": """About Infosys\nInfosys is a global leader in next-generation digital services and consulting. We enable clients in more than 50 countries to navigate their digital transformation.\n\nRole Overview\nAs a {role} at Infosys, you will collaborate with cross-functional teams to deliver high-quality software solutions to global Fortune 500 clients.\n\nResponsibilities\n• Design, develop and maintain scalable enterprise applications\n• Work with global delivery teams across time zones\n• Participate in client workshops and requirement gathering\n• Contribute to Agile sprints and ensure timely deliverables\n\nRequirements\n• 2+ years experience in relevant technology stack\n• Strong problem-solving and analytical skills\n• Experience with cloud platforms (AWS/Azure/GCP)\n• Good communication skills\n\nBenefits\n• Competitive CTC with performance bonuses\n• Health insurance for self and family\n• Work-from-home flexibility\n• Global exposure and training programs""",
        "source": "naukri",
        "apply_url": "https://www.infosys.com/careers",
        "salary_range": "₹8L - ₹25L",
        "job_type": "Full-time",
    },
    {
        "company_name": "TCS",
        "job_title": "Senior {role}",
        "location": "{location}",
        "short_description": "Tata Consultancy Services seeks a Senior {role} to drive digital transformation initiatives for global clients across banking, retail, and healthcare verticals.",
        "full_description": """About TCS\nTata Consultancy Services is a global IT services, consulting, and business solutions company. With over 600,000 associates across 55 countries, TCS is a pioneer in technology-led transformation.\n\nWhat You'll Do\n• Lead technical design and architecture discussions\n• Mentor junior developers and conduct code reviews\n• Collaborate with global delivery centers on large-scale projects\n• Drive innovation through TCS's internal research programs\n\nSkills Required\n• 4+ years of experience as {role}\n• Proficiency in Java, Python, or .NET\n• Experience with microservices and cloud-native development\n• Strong knowledge of DevOps practices\n\nPerks\n• Industry-leading salary structure\n• Provident fund and gratuity\n• International onsite opportunities\n• TCS learning platform access""",
        "source": "linkedin",
        "apply_url": "https://www.tcs.com/careers",
        "salary_range": "₹10L - ₹30L",
        "job_type": "Full-time",
    },
    {
        "company_name": "Wipro",
        "job_title": "{role} - Digital",
        "location": "{location}",
        "short_description": "Wipro is hiring a {role} for its Digital division. Help Fortune 500 companies reimagine their business with cutting-edge technology.",
        "full_description": """About Wipro\nWipro Limited is a leading technology services and consulting company. We partner with global businesses to build innovative and robust solutions.\n\nDigital Division\nJoin a team working on the most ambitious digital transformation projects across industries including BFSI, healthcare, and manufacturing.\n\nRole Expectations\n• Build and deploy enterprise-grade digital solutions\n• Work with pre-sales teams to scope technical requirements\n• Contribute to Wipro's open source and innovation labs\n• Engage with clients to understand business challenges\n\nRequired Experience\n• 3+ years as a {role}\n• Strong foundation in agile and scrum methodologies\n• Knowledge of modern CI/CD pipelines\n• Excellent written and verbal communication\n\nWhat We Offer\n• Competitive salary with annual reviews\n• Onsite project opportunities\n• Learning & development stipend\n• Wellness programs""",
        "source": "indeed",
        "apply_url": "https://careers.wipro.com",
        "salary_range": "₹9L - ₹28L",
        "job_type": "Full-time",
    },
    {
        "company_name": "Flipkart",
        "job_title": "{role} - Commerce Platform",
        "location": "{location}",
        "short_description": "Flipkart is seeking a talented {role} to help build India's most loved e-commerce platform, serving 450 million+ customers.",
        "full_description": """About Flipkart\nFounded in 2007, Flipkart is India's homegrown e-commerce marketplace. We serve hundreds of millions of customers and enable millions of sellers.\n\nThe Engineering Challenge\nAt Flipkart, scale is everything. Our systems handle millions of transactions, real-time inventory updates, and hyper-personalized recommendations every single day.\n\nYour Responsibilities\n• Design scalable systems that power India's largest e-commerce platform\n• Solve real-world problems around search, recommendations, and logistics\n• Ship features used by 450 million+ customers\n• Collaborate with product, design, and data science teams\n\nWhat We're Looking For\n• 3–7 years of experience as a {role}\n• Expertise in distributed systems and high-throughput architectures\n• Strong coding skills in Java, Go, or Python\n• Data-driven mindset with SQL/NoSQL proficiency\n\nBenefits\n• Top-of-market compensation + ESOPs\n• Flexible work policy\n• World-class engineering culture\n• Health & wellness benefits""",
        "source": "wellfound",
        "apply_url": "https://www.flipkartcareers.com",
        "salary_range": "₹20L - ₹55L",
        "job_type": "Full-time",
    },
    {
        "company_name": "Zomato",
        "job_title": "{role} - Hyperpure",
        "location": "{location}",
        "short_description": "Zomato is looking for a passionate {role} to work on systems that power food delivery for millions of Indians every day.",
        "full_description": """About Zomato\nZomato is India's leading food delivery and restaurant discovery platform. We connect millions of customers with great food from restaurants they love.\n\nWhy Zomato\nWe're solving hard, real-world logistics and matching problems at massive scale. Our engineering team builds systems that process hundreds of thousands of orders daily.\n\nWhat You'll Build\n• Real-time delivery logistics and routing algorithms\n• Restaurant and menu management systems\n• Hyperlocal search and recommendation engines\n• Fraud detection and payment systems\n\nIdeal Candidate\n• 2–5 years of experience as {role}\n• Passion for building consumer-grade products\n• Strong problem-solving skills\n• Experience with real-time data processing\n\nPerks\n• Competitive salary + ESOPs\n• Free Zomato Pro subscription\n• Flexible hours\n• Health insurance""",
        "source": "naukri",
        "apply_url": "https://www.zomato.com/careers",
        "salary_range": "₹18L - ₹45L",
        "job_type": "Full-time",
    },
    {
        "company_name": "Paytm",
        "job_title": "Senior {role}",
        "location": "{location}",
        "short_description": "Paytm is hiring a Senior {role} to build the future of digital payments and financial services in India.",
        "full_description": """About Paytm\nPaytm is India's leading digital payments and financial services company. We enable 300 million+ consumers and 20 million merchants with seamless digital transactions.\n\nFintech at Scale\nBuilding for Paytm means working on systems that process billions in transactions daily, with zero tolerance for downtime.\n\nResponsibilities\n• Build robust payment gateways and wallet services\n• Develop fraud detection and risk scoring systems\n• Work on real-time transaction processing pipelines\n• Ensure 99.99% uptime for critical financial services\n\nRequired Skills\n• 4+ years experience as {role}\n• Deep understanding of distributed systems\n• Knowledge of financial regulations and compliance\n• Experience with high-velocity, low-latency systems\n\nCompensation\n• Market-competitive salary\n• Performance-linked bonuses\n• ESOPs\n• Comprehensive health coverage""",
        "source": "linkedin",
        "apply_url": "https://paytm.com/careers",
        "salary_range": "₹22L - ₹60L",
        "job_type": "Full-time",
    },
    {
        "company_name": "Swiggy",
        "job_title": "{role} - Growth",
        "location": "{location}",
        "short_description": "Swiggy needs a {role} to scale India's fastest growing food and quick-commerce platform to the next 100 million users.",
        "full_description": """About Swiggy\nSwiggy is India's leading on-demand delivery platform with a tech-first approach to solving hyperlocal logistics. We serve over 500 cities across India.\n\nEngineering at Swiggy\nEvery line of code you write impacts the hunger of millions. Our systems handle demand spikes, real-time location tracking, and smart order routing simultaneously.\n\nWhat You'll Do\n• Optimize delivery partner allocation algorithms\n• Build A/B experimentation frameworks\n• Develop analytics dashboards for business intelligence\n• Create high-performance mobile and web experiences\n\nIdeal Profile\n• 2–6 years of experience as {role}\n• Passion for hyperlocal technology challenges\n• Strong algorithmic thinking\n• Experience with real-time geospatial systems is a plus\n\nBenefits\n• ESOP participation\n• Swiggy One membership\n• Flexible work from home\n• Relocation assistance""",
        "source": "wellfound",
        "apply_url": "https://careers.swiggy.com",
        "salary_range": "₹20L - ₹50L",
        "job_type": "Full-time",
    },
    {
        "company_name": "Zoho",
        "job_title": "{role}",
        "location": "{location}",
        "short_description": "Zoho is seeking a {role} to build the next generation of cloud business software used by 80 million users worldwide.",
        "full_description": """About Zoho\nZoho is a global technology company operating from Chennai. We develop cloud-based business software and are one of the world's most prolific software companies.\n\nThe Zoho Way\nWe're bootstrapped, profitable, and growing. At Zoho, engineers have end-to-end ownership of products — from design to deployment.\n\nYour Role\n• Build and maintain Zoho's suite of 55+ cloud applications\n• Design intuitive UIs for complex business workflows\n• Optimize backend services for global scale\n• Collaborate closely with product managers and UX designers\n\nRequirements\n• 2+ years of experience as {role}\n• Strong CS fundamentals\n• Self-driven with ownership mindset\n• Good in at least one of: Java, C++, Python, JavaScript\n\nWhat Zoho Offers\n• Competitive salary without outside funding pressure\n• Long-term career growth\n• Strong engineering culture\n• Work-from-Chennai flexibility with occasional travel""",
        "source": "naukri",
        "apply_url": "https://www.zoho.com/careers",
        "salary_range": "₹12L - ₹35L",
        "job_type": "Full-time",
    },
    {
        "company_name": "Freshworks",
        "job_title": "Staff {role}",
        "location": "{location}",
        "short_description": "Freshworks is looking for a Staff {role} to build delightful SaaS products used by 60,000+ businesses globally.",
        "full_description": """About Freshworks\nFreshworks makes it fast and easy for businesses to delight their customers and employees. We are a global SaaS company headquartered in San Mateo, with major R&D in Chennai.\n\nStaff Engineering at Freshworks\nAs a Staff {role}, you're a force multiplier — influencing architecture, mentoring engineers, and driving cross-team technical decisions.\n\nKey Responsibilities\n• Architect scalable multi-tenant SaaS platforms\n• Drive technical vision for product squads\n• Establish engineering standards and best practices\n• Partner with product leadership on roadmap decisions\n\nRequired Experience\n• 6+ years of software development, 2+ at staff level\n• Deep expertise in full-stack development\n• Proven track record of cross-functional technical leadership\n• Experience with SaaS product architecture\n\nCompensation\n• Industry-leading salary + RSUs\n• Health insurance for family\n• Learning and conference budget\n• Remote-friendly culture""",
        "source": "linkedin",
        "apply_url": "https://careers.freshworks.com",
        "salary_range": "₹30L - ₹75L",
        "job_type": "Full-time",
    },
    {
        "company_name": "Ola",
        "job_title": "{role} - Mobility",
        "location": "{location}",
        "short_description": "Ola is hiring a {role} to build intelligent mobility solutions for India's 1.4 billion people — from ride-hailing to EVs.",
        "full_description": """About Ola\nOla is India's largest mobility platform, offering ride-hailing, EVs, financial services, and more. We're on a mission to build mobility for a billion people.\n\nEngineering at Ola\nOur systems handle millions of rides per day, route optimization at city scale, and real-time supply-demand balancing across 250+ cities.\n\nWhat You'll Build\n• Real-time dispatch and routing systems\n• EV fleet management and telematics platforms\n• Driver and rider experience products\n• Payments and financial services infrastructure\n\nRequired Skills\n• 3+ years of experience as {role}\n• Strong data structures and algorithms foundation\n• Experience with real-time systems\n• Passion for solving mobility challenges at scale\n\nBenefits\n• Competitive salary + ESOPs\n• Relocation support\n• Health & accident insurance\n• Ola ride credits""",
        "source": "wellfound",
        "apply_url": "https://www.olacabs.com/careers",
        "salary_range": "₹18L - ₹50L",
        "job_type": "Full-time",
    },
    {
        "company_name": "PhonePe",
        "job_title": "{role} - Payments",
        "location": "{location}",
        "short_description": "PhonePe is seeking a {role} to build digital payment infrastructure that enables 500 million+ Indians to transact seamlessly.",
        "full_description": """About PhonePe\nPhonePe is India's leading payments app and financial services platform. We process billions of UPI transactions and serve 500M+ registered users.\n\nFintech Engineering\nAt PhonePe, you'll work on one of the highest-throughput financial systems in India — handling peak loads during festivals and IPL matches.\n\nYour Impact\n• Build UPI, wallet, and payment gateway systems\n• Develop merchant onboarding and KYC workflows\n• Create real-time fraud detection and alerting\n• Scale infrastructure to handle 5000+ TPS\n\nWhat We're Looking For\n• 3–8 years of experience as {role}\n• Experience with distributed transactions\n• Knowledge of PCI-DSS and RBI compliance\n• Expertise in Java, Go, or Python\n\nPerks\n• Top-tier compensation + ESOPs\n• Premium health coverage\n• Learning budget\n• Flexible work policy""",
        "source": "naukri",
        "apply_url": "https://careers.phonepe.com",
        "salary_range": "₹25L - ₹65L",
        "job_type": "Full-time",
    },
    {
        "company_name": "BYJU'S",
        "job_title": "{role} - EdTech",
        "location": "{location}",
        "short_description": "BYJU'S is hiring a {role} to reimagine how 150 million learners across India and the world discover the joy of learning.",
        "full_description": """About BYJU'S\nBYJU'S is the world's largest EdTech company. Our flagship learning app has revolutionized how students learn — with over 150 million registered learners globally.\n\nProduct Engineering\nWe build adaptive learning platforms that personalize education for every learner — from kindergarten to competitive exam preparation.\n\nRole Details\n• Build interactive learning modules with rich media\n• Work on recommendation engines for personalized learning paths\n• Develop assessment and analytics systems\n• Create offline-first experiences for low-connectivity regions\n\nIdeal Background\n• 2–5 years of experience as {role}\n• Passion for education and product excellence\n• Strong mobile or web development experience\n• Interest in data-driven product decisions\n\nBenefits\n• Competitive compensation\n• BYJU'S courses for family\n• Health insurance\n• Flexible work arrangements""",
        "source": "linkedin",
        "apply_url": "https://careers.byjus.com",
        "salary_range": "₹15L - ₹40L",
        "job_type": "Full-time",
    },
]

# Combined pool: global tech companies + Indian companies
ALL_COMPANY_TEMPLATES = MOCK_JOBS_TEMPLATE + INDIAN_COMPANY_TEMPLATES


def generate_mock_jobs(role: str, location: str, count: int = 8) -> List[Dict[str, Any]]:
    """Generate mock job listings for a role+location using templates from the full pool."""
    # Use a seeded shuffle so each (role, location) pair gets a consistent but unique set
    rng = random.Random(f"{location.lower()}:{role.lower()}")
    pool = list(ALL_COMPANY_TEMPLATES)
    rng.shuffle(pool)

    jobs = []
    days_rng = random.Random(f"{location}:{role}:days")
    days_ago = list(range(1, 30))

    for template in pool[:count]:
        job = {
            "id": str(uuid.uuid4()),
            "company_name": template["company_name"],
            "job_title": template["job_title"].replace("{role}", role),
            "location": template["location"].replace("{location}", location),
            "short_description": template["short_description"].replace("{role}", role),
            "full_description": template["full_description"].replace("{role}", role),
            "source": template["source"],
            "apply_url": template["apply_url"],
            "salary_range": template["salary_range"],
            "job_type": template["job_type"],
            "scraped_at": (datetime.utcnow() - timedelta(days=days_rng.choice(days_ago))).isoformat(),
        }
        jobs.append(job)

    return jobs


# Common roles to sweep when exploring by location
_EXPLORE_ROLES = [
    "Software Engineer",
    "Frontend Developer",
    "Backend Developer",
    "Full Stack Developer",
    "Data Scientist",
    "Machine Learning Engineer",
    "DevOps Engineer",
    "Cloud Architect",
    "Product Manager",
    "UX Designer",
    "Data Analyst",
    "AI Engineer",
    "Mobile Developer",
    "Security Engineer",
    "QA Engineer",
]

# How many companies to show per city (out of 20 in the pool)
_COMPANIES_PER_CITY = 10


def generate_jobs_by_location(location: str) -> List[Dict[str, Any]]:
    """
    Generate jobs across many roles for a given location and return them
    grouped by company. Each city gets a different, consistent subset of companies
    using a city-seeded shuffle of the full template pool.
    """
    # Seed shuffle with the city name so each city always returns the same companies
    # but the subset differs per city
    rng = random.Random(location.lower())
    city_templates = list(ALL_COMPANY_TEMPLATES)
    rng.shuffle(city_templates)
    city_pool = city_templates[:_COMPANIES_PER_CITY]
    city_company_names = {t["company_name"] for t in city_pool}

    # Gather jobs for all explore roles
    all_jobs: List[Dict[str, Any]] = []
    for role in _EXPLORE_ROLES:
        for template in city_pool:
            days_rng = random.Random(f"{location}:{role}:{template['company_name']}")
            days_ago = list(range(1, 30))
            job = {
                "id": str(uuid.uuid4()),
                "company_name": template["company_name"],
                "job_title": template["job_title"].replace("{role}", role),
                "location": location,
                "short_description": template["short_description"].replace("{role}", role),
                "full_description": template["full_description"].replace("{role}", role),
                "source": template["source"],
                "apply_url": template["apply_url"],
                "salary_range": template["salary_range"],
                "job_type": template["job_type"],
                "scraped_at": (datetime.utcnow() - timedelta(days=days_rng.choice(days_ago))).isoformat(),
            }
            all_jobs.append(job)

    # Group by company
    by_company: Dict[str, Dict] = {}
    for job in all_jobs:
        company = job["company_name"]
        if company not in by_company:
            by_company[company] = {
                "company_name": company,
                "location": job["location"],
                "apply_url": job["apply_url"],
                "roles": [],
            }
        existing_titles = {r["job_title"] for r in by_company[company]["roles"]}
        if job["job_title"] not in existing_titles:
            by_company[company]["roles"].append({
                "id": job["id"],
                "job_title": job["job_title"],
                "salary_range": job["salary_range"],
                "job_type": job["job_type"],
            })

    # Sort companies by name; sort roles within each company
    result = sorted(by_company.values(), key=lambda c: c["company_name"])
    for company in result:
        company["roles"].sort(key=lambda r: r["job_title"])
    return result



# ─────────────────────────────────────────────
# Base Scraper
# ─────────────────────────────────────────────

class BaseScraper(ABC):
    """Abstract base class for all job scrapers."""

    name: str = "base"

    def __init__(self):
        self.delay = settings.SCRAPER_DELAY_SECONDS
        self.max_jobs = settings.MAX_JOBS_PER_SOURCE

    async def _rate_limit(self):
        await asyncio.sleep(self.delay + random.uniform(0, 1))

    def _normalize_job(self, raw: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize a raw scraped job dict."""
        return {
            "id": str(uuid.uuid4()),
            "company_name": (raw.get("company_name") or "Unknown Company").strip(),
            "job_title": (raw.get("job_title") or "Unknown Title").strip(),
            "location": (raw.get("location") or "Remote").strip(),
            "short_description": (raw.get("short_description") or "")[:500],
            "full_description": raw.get("full_description") or raw.get("short_description") or "",
            "source": self.name,
            "apply_url": raw.get("apply_url") or "",
            "salary_range": raw.get("salary_range") or "",
            "job_type": raw.get("job_type") or "Full-time",
            "scraped_at": datetime.utcnow().isoformat(),
        }

    def _deduplicate(self, jobs: List[Dict]) -> List[Dict]:
        seen = set()
        unique = []
        for job in jobs:
            key = (job["company_name"].lower(), job["job_title"].lower())
            if key not in seen:
                seen.add(key)
                unique.append(job)
        return unique

    @abstractmethod
    async def scrape(self, role: str, location: str) -> List[Dict[str, Any]]:
        pass


# ─────────────────────────────────────────────
# Indeed Scraper
# ─────────────────────────────────────────────

class IndeedScraper(BaseScraper):
    """Scrapes Indeed jobs using httpx + BeautifulSoup fallback."""

    name = "indeed"

    async def scrape(self, role: str, location: str) -> List[Dict[str, Any]]:
        logger.info(f"[Indeed] Scraping: role={role}, location={location}")
        try:
            jobs = await self._scrape_indeed(role, location)
            logger.info(f"[Indeed] Found {len(jobs)} jobs")
            return self._deduplicate(jobs)
        except Exception as e:
            logger.warning(f"[Indeed] Scraping failed: {e}. Using mock data.")
            return []

    async def _scrape_indeed(self, role: str, location: str) -> List[Dict]:
        role_encoded = role.replace(" ", "+")
        location_encoded = location.replace(" ", "+")
        url = f"https://www.indeed.com/jobs?q={role_encoded}&l={location_encoded}&limit=20"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
        }

        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            await self._rate_limit()
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        job_cards = soup.find_all("div", class_=re.compile(r"job_seen_beacon|jobsearch-ResultsList"))

        jobs = []
        for card in job_cards[:self.max_jobs]:
            try:
                title_el = card.find(["h2", "a"], class_=re.compile(r"jobTitle|title"))
                company_el = card.find(["span", "div"], class_=re.compile(r"companyName|company"))
                location_el = card.find(["div", "span"], class_=re.compile(r"companyLocation|location"))
                snippet_el = card.find(["div", "span"], class_=re.compile(r"job-snippet|description"))
                link_el = card.find("a", href=re.compile(r"/rc/|/clk"))

                if not title_el:
                    continue

                apply_url = ""
                if link_el and link_el.get("href"):
                    href = link_el["href"]
                    apply_url = f"https://www.indeed.com{href}" if href.startswith("/") else href

                jobs.append(self._normalize_job({
                    "job_title": title_el.get_text(strip=True),
                    "company_name": company_el.get_text(strip=True) if company_el else "Unknown",
                    "location": location_el.get_text(strip=True) if location_el else location,
                    "short_description": snippet_el.get_text(strip=True) if snippet_el else "",
                    "apply_url": apply_url,
                }))
            except Exception:
                continue

        return jobs


# ─────────────────────────────────────────────
# Wellfound Scraper
# ─────────────────────────────────────────────

class WellfoundScraper(BaseScraper):
    """Scrapes Wellfound (AngelList) startup jobs."""

    name = "wellfound"

    async def scrape(self, role: str, location: str) -> List[Dict[str, Any]]:
        logger.info(f"[Wellfound] Scraping: role={role}, location={location}")
        try:
            jobs = await self._scrape_wellfound(role, location)
            logger.info(f"[Wellfound] Found {len(jobs)} jobs")
            return self._deduplicate(jobs)
        except Exception as e:
            logger.warning(f"[Wellfound] Scraping failed: {e}. Using mock data.")
            return []

    async def _scrape_wellfound(self, role: str, location: str) -> List[Dict]:
        role_slug = role.lower().replace(" ", "-")
        location_slug = location.lower().replace(" ", "-")
        url = f"https://wellfound.com/role/{role_slug}?location={location_slug}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
        }

        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            await self._rate_limit()
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        listings = soup.find_all("div", class_=re.compile(r"JobListing|job-listing|startup-job"))

        jobs = []
        for item in listings[:self.max_jobs]:
            try:
                title_el = item.find(["h2", "h3", "a"], class_=re.compile(r"title|role"))
                company_el = item.find(["span", "div", "a"], class_=re.compile(r"company|startup"))
                location_el = item.find(["span"], class_=re.compile(r"location"))
                desc_el = item.find(["p", "div"], class_=re.compile(r"description|snippet"))

                if not title_el:
                    continue

                jobs.append(self._normalize_job({
                    "job_title": title_el.get_text(strip=True),
                    "company_name": company_el.get_text(strip=True) if company_el else "Startup",
                    "location": location_el.get_text(strip=True) if location_el else location,
                    "short_description": desc_el.get_text(strip=True) if desc_el else "",
                    "apply_url": url,
                }))
            except Exception:
                continue

        return jobs


# ─────────────────────────────────────────────
# Orchestrator
# ─────────────────────────────────────────────

class JobScraperOrchestrator:
    """
    Returns mock data INSTANTLY, then attempts live scraping with a short
    timeout as a best-effort supplement.  This guarantees the API always
    responds within a second on the happy path.
    """

    def __init__(self):
        self.scrapers = [IndeedScraper(), WellfoundScraper()]
        # Short timeout so live scrapers never block the response
        self._live_timeout = 5.0

    async def _try_live_scrape(self, role: str, location: str) -> List[Dict]:
        """Attempt live scraping with a hard wall-clock timeout."""
        tasks = [scraper.scrape(role, location) for scraper in self.scrapers]
        try:
            results = await asyncio.wait_for(
                asyncio.gather(*tasks, return_exceptions=True),
                timeout=self._live_timeout,
            )
        except asyncio.TimeoutError:
            logger.warning("Live scraping timed out — skipping")
            return []

        live_jobs = []
        for res in results:
            if isinstance(res, list):
                live_jobs.extend(res)
        return live_jobs

    async def scrape_all(self, role: str, location: str) -> List[Dict[str, Any]]:
        logger.info(f"Fetching jobs: role='{role}', location='{location}'")

        # 1. Always start with rich mock data (instant)
        mock_jobs = generate_mock_jobs(role, location)

        # 2. Best-effort live scrape with short timeout
        live_jobs = await self._try_live_scrape(role, location)

        if live_jobs:
            # Merge: live first, then mock to fill remainder
            existing_titles = {j["job_title"].lower() for j in live_jobs}
            for m in mock_jobs:
                if m["job_title"].lower() not in existing_titles:
                    live_jobs.append(m)
            all_jobs = live_jobs
            logger.info(f"Live scraping succeeded: {len(live_jobs)} jobs")
        else:
            all_jobs = mock_jobs
            logger.info(f"Serving {len(all_jobs)} mock jobs (live scraping unavailable)")

        return all_jobs


orchestrator = JobScraperOrchestrator()

