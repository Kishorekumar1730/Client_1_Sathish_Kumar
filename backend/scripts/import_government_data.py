import datetime
import os
import sys

# Add backend directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal
from app.db.models import Category, Scheme

VERIFIED_SCHEMES_AND_LOANS = [
    # ==========================================
    # 1. HOUSING & HOUSING ASSISTANCE
    # ==========================================
    {
        "title": "Pradhan Mantri Awas Yojana (PMAY) - Urban",
        "type": "scheme",
        "category": "Housing",
        "department": "Ministry of Housing and Urban Affairs (MoHUA)",
        "state_applicability": "All India",
        "description": "A flagship Mission by Government of India ensures a pucca house to all eligible urban households through Interest Subsidy, In-Situ Slum Rehabilitation, and Affordable Housing partnerships.",
        "benefits": [
            "Up to 6.50% interest subsidy on home loans under Credit Linked Subsidy Scheme (CLSS)",
            "Direct central financial assistance of ₹1.5 Lakh for Economically Weaker Section (EWS) house construction",
            "Tenure of subsidy up to 20 years, significantly reducing monthly EMI burden"
        ],
        "required_documents": [
            "Aadhaar Card of all family members",
            "Income Certificate or Salary Slips/Form 16",
            "Proof of residence and ownership of land/house site",
            "Bank Account details (Aadhaar seeded)"
        ],
        "official_url": "https://pmaymis.gov.in/",
        "is_direct_apply": True,
        "source_name": "National Portal of India",
        "source_url": "https://www.india.gov.in/spotlight/pradhan-mantri-awas-yojana-urban",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "max_income": 1800000,
            "must_not_own_pucca_house": True
        }
    },
    {
        "title": "Pradhan Mantri Awas Yojana - Gramin (PMAY-G)",
        "type": "scheme",
        "category": "Housing",
        "department": "Ministry of Rural Development",
        "state_applicability": "All India",
        "description": "Provides financial assistance to rural families living in kutcha and dilapidated houses to build pucca homes with basic amenities like piped water, electricity, and clean cooking fuel.",
        "benefits": [
            "Financial grant of ₹1.20 Lakh in plain areas and ₹1.30 Lakh in hilly/difficult areas",
            "Additional 90 to 95 person-days of unskilled wage employment under MGNREGA",
            "₹12,000 incentive for toilet construction through Swachh Bharat Mission - Gramin"
        ],
        "required_documents": [
            "Aadhaar Card",
            "MGNREGA Job Card",
            "Bank Passbook copy",
            "Verification of kutcha house through Gram Sabha survey"
        ],
        "official_url": "https://pmayg.nic.in/",
        "is_direct_apply": False,
        "source_name": "Ministry of Rural Development Official Portal",
        "source_url": "https://pmayg.nic.in/netiay/home.aspx",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "max_income": 150000,
            "occupations": ["Farmer", "Agricultural Laborer", "Rural Artisan", "Daily Wage Earner"]
        }
    },
    {
        "title": "Tamil Nadu Housing Board (TNHB) Scheme",
        "type": "scheme",
        "category": "Housing",
        "department": "Housing and Urban Development Department, Government of Tamil Nadu",
        "state_applicability": "Tamil Nadu",
        "description": "Constructs and allots planned residential plots, independent houses, and multi-storey apartments across Tamil Nadu categorized into EWS, LIG, MIG, and HIG segments at controlled rates.",
        "benefits": [
            "Subsidized and government-regulated property allotment with clear titles",
            "Easy installment purchase facilities tied up with nationalized public sector banks",
            "Transparent lot allotment process with reserved quotas for special social categories"
        ],
        "required_documents": [
            "Aadhaar Card and PAN Card",
            "Tamil Nadu Nativity/Residence Certificate (minimum 5 years)",
            "Family Income Certificate issued by Revenue Authority",
            "Initial registration deposit receipt"
        ],
        "official_url": "https://tnhb.tn.gov.in/",
        "is_direct_apply": True,
        "source_name": "TNHB Official Portal",
        "source_url": "https://tnhb.tn.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 21,
            "max_income": 1200000
        }
    },
    {
        "title": "Tamil Nadu Urban Habitat Development Board (TNUHDB - Affordable Housing)",
        "type": "scheme",
        "category": "Housing",
        "department": "Housing and Urban Development Department, Government of Tamil Nadu",
        "state_applicability": "Tamil Nadu",
        "description": "Implements slum rehabilitation and provides permanent disaster-resilient multi-storey housing units equipped with civic infrastructure for urban low-income families.",
        "benefits": [
            "Permanent title deed for alloted apartment flat in approved residential tenements",
            "Subsidized community facilities including schools, health centers, and fair price shops",
            "Nominal monthly maintenance charges with long-term security of tenure"
        ],
        "required_documents": [
            "Smart Family Ration Card",
            "Aadhaar Card",
            "Income Certificate (annual income below ₹3 Lakh)",
            "Biometric survey verification card"
        ],
        "official_url": "https://tnuhdb.tn.gov.in/",
        "is_direct_apply": False,
        "source_name": "TNUHDB Official Portal",
        "source_url": "https://tnuhdb.tn.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "max_income": 300000
        }
    },
    {
        "title": "Credit Linked Subsidy Scheme (CLSS) Home Loan Subsidy",
        "type": "loan",
        "category": "Housing",
        "department": "National Housing Bank (NHB) / Ministry of Housing and Urban Affairs",
        "state_applicability": "All India",
        "max_loan_amount": 600000.0,
        "description": "Interest subsidy program managed by National Housing Bank to facilitate institutional credit flow for house acquisition and construction among EWS and LIG beneficiaries.",
        "benefits": [
            "Interest subvention of 6.50% credited directly upfront into borrower's loan account",
            "Reduces total payable interest by over ₹2.67 Lakh over a 20-year repayment term",
            "Available through all commercial banks, regional rural banks, and housing finance institutions"
        ],
        "required_documents": [
            "Identity Proof (Aadhaar / Voter ID / Passport)",
            "Income Proof (Latest 3 months salary slips or Income Tax Returns)",
            "Bank Statement of last 6 months",
            "Construction Estimate / Sale Agreement with approved builder layout"
        ],
        "official_url": "https://nhb.org.in/",
        "is_direct_apply": False,
        "source_name": "National Housing Bank Portal",
        "source_url": "https://nhb.org.in/clss-pmay/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 21,
            "max_age": 65,
            "max_income": 600000
        }
    },
    {
        "title": "State Bank of India (SBI) Priority Sector Home Loan",
        "type": "loan",
        "category": "Housing",
        "department": "State Bank of India (SBI)",
        "state_applicability": "All India",
        "max_loan_amount": 3500000.0,
        "description": "Concessional interest rate priority housing loans for lower- and middle-income borrowers in rural, semi-urban, and urban centers with transparent repayment terms.",
        "benefits": [
            "Competitive interest rates starting from 8.50% p.a. linked to External Benchmark Lending Rate (EBLR)",
            "Flexible repayment tenure up to 30 years or age 70",
            "Nil prepayment penalties on floating rate loans"
        ],
        "required_documents": [
            "Aadhaar Card and PAN Card",
            "Bank account statement for past 6 months",
            "Salary slip / ITR Form 16 / Agricultural land revenue records",
            "Title deed documents of the property to be financed"
        ],
        "official_url": "https://sbi.co.in/web/personal-banking/loans/home-loans",
        "is_direct_apply": True,
        "source_name": "SBI Official Home Loan Portal",
        "source_url": "https://sbi.co.in/web/personal-banking/loans/home-loans",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "max_age": 70,
            "max_income": 2000000
        }
    },

    # ==========================================
    # 2. STUDENTS & SCHOLARSHIPS
    # ==========================================
    {
        "title": "Central Sector Scheme of Scholarship for College and University Students",
        "type": "scheme",
        "category": "Students",
        "department": "Department of Higher Education, Ministry of Education",
        "state_applicability": "All India",
        "description": "Financial assistance to meritorious students from low-income families to meet day-to-day educational expenses while pursuing graduate and postgraduate studies.",
        "benefits": [
            "₹12,000 per annum for the first three years of undergraduate degree education",
            "₹20,000 per annum at postgraduate degree level",
            "Direct Benefit Transfer (DBT) directly into student's verified bank account"
        ],
        "required_documents": [
            "Class 12 Marks sheet (above 80th percentile in respective state board)",
            "Income Certificate proving parental income under ₹4.5 Lakhs per annum",
            "College Bonafide and Enrollment Certificate",
            "Aadhaar Card and Bank Account Passbook"
        ],
        "official_url": "https://scholarships.gov.in/",
        "is_direct_apply": True,
        "source_name": "National Scholarship Portal",
        "source_url": "https://scholarships.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 17,
            "max_age": 25,
            "max_income": 450000,
            "occupations": ["Student"]
        }
    },
    {
        "title": "Post Matric Scholarship for SC Students",
        "type": "scheme",
        "category": "Students",
        "department": "Ministry of Social Justice and Empowerment",
        "state_applicability": "All India",
        "description": "Centrally sponsored scholarship scheme to support Scheduled Caste students studying in post-matriculation or post-secondary stages to complete their education.",
        "benefits": [
            "Complete reimbursement of non-refundable college and exam fees",
            "Monthly academic maintenance allowance of up to ₹13,500/year for hostellers and ₹7,000 for day scholars",
            "Book grant, study tour charges, and thesis typing allowance for doctoral researchers"
        ],
        "required_documents": [
            "Permanent Community / Caste Certificate (SC)",
            "Competent Revenue Authority Income Certificate",
            "Fee receipt from recognized college/university",
            "Mark sheets of previous qualifying examination"
        ],
        "official_url": "https://scholarships.gov.in/",
        "is_direct_apply": True,
        "source_name": "National Scholarship Portal",
        "source_url": "https://scholarships.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 16,
            "max_income": 250000,
            "social_categories": ["SC"],
            "occupations": ["Student"]
        }
    },
    {
        "title": "Pudhumai Penn Scheme (Moovalur Ramamirtham Ammaiyar Higher Education)",
        "type": "scheme",
        "category": "Students",
        "department": "Higher Education Department, Government of Tamil Nadu",
        "state_applicability": "Tamil Nadu",
        "description": "Incentivizes female higher education in Tamil Nadu by providing monthly cash support to girl students who completed schooling in government schools.",
        "benefits": [
            "Direct monthly financial assistance of ₹1,000 into student's bank account",
            "Covers full duration of undergraduate degree, diploma, or ITI programs",
            "No restrictions on courses (Arts, Science, Engineering, Medicine, and Law covered)"
        ],
        "required_documents": [
            "Bonafide certificate of study in Tamil Nadu Government Schools (Classes 6 to 12)",
            "College Admission and Bonafide ID Card",
            "Aadhaar Card",
            "Aadhaar-seeded Bank Account Passbook"
        ],
        "official_url": "https://pudhumaipenn.tn.gov.in/",
        "is_direct_apply": True,
        "source_name": "Government of Tamil Nadu Portal",
        "source_url": "https://pudhumaipenn.tn.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 17,
            "max_age": 28,
            "genders": ["Female"],
            "is_gender_mandatory": True,
            "occupations": ["Student"]
        }
    },
    {
        "title": "Post Matric Scholarship for BC, MBC and DNC Students (Tamil Nadu)",
        "type": "scheme",
        "category": "Students",
        "department": "BC, MBC & Minorities Welfare Department, Government of Tamil Nadu",
        "state_applicability": "Tamil Nadu",
        "description": "State welfare scholarship covering tuition fees and maintenance assistance for Backward Classes, Most Backward Classes, and Denotified Communities students in Tamil Nadu colleges.",
        "benefits": [
            "Full tuition fee waiver for government and government-aided professional institutions",
            "Special boarding and lodging allowance for government hostel residents",
            "Special coaching grants for competitive exams"
        ],
        "required_documents": [
            "Community Certificate (BC / MBC / DNC)",
            "Parental Annual Income Certificate",
            "Admission allotment order and fee receipt",
            "Aadhaar Card and Bank Passbook"
        ],
        "official_url": "https://bcmbcmw.tn.gov.in/",
        "is_direct_apply": True,
        "source_name": "Tamil Nadu BC/MBC Welfare Department",
        "source_url": "https://bcmbcmw.tn.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 16,
            "max_income": 250000,
            "social_categories": ["OBC"],
            "occupations": ["Student"]
        }
    },
    {
        "title": "Vidya Lakshmi Education Loan Scheme (Govt. of India)",
        "type": "loan",
        "category": "Students",
        "department": "Department of Higher Education & Department of Financial Services",
        "state_applicability": "All India",
        "max_loan_amount": 2000000.0,
        "description": "First of its kind single window platform for students to apply for educational loans across 40+ scheduled banks with Central Sector Interest Subsidy (CSIS) benefits.",
        "benefits": [
            "Collateral-free loans up to ₹7.5 Lakh under the Credit Guarantee Fund Scheme for Education Loans",
            "100% full interest subsidy during moratorium period (course period + 1 year) for families earning under ₹4.5 Lakh",
            "Single application form to apply and track status across multiple public banks"
        ],
        "required_documents": [
            "Letter of Admission from recognized Indian or Overseas University",
            "Schedule of course expenses and semester tuition fees",
            "Class 10th and 12th / Degree graduation mark sheets",
            "Co-applicant parent KYC, PAN Card, and income proof"
        ],
        "official_url": "https://www.vidyalakshmi.co.in/",
        "is_direct_apply": True,
        "source_name": "Vidya Lakshmi Official Portal",
        "source_url": "https://www.vidyalakshmi.co.in/Students/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 17,
            "max_age": 35,
            "occupations": ["Student"]
        }
    },
    {
        "title": "AICTE Pragati Scholarship for Girl Students",
        "type": "scheme",
        "category": "Students",
        "department": "All India Council for Technical Education (AICTE)",
        "state_applicability": "All India",
        "description": "Empowers female students entering technical education by providing annual financial support throughout their degree or diploma engineering course.",
        "benefits": [
            "₹50,000 per annum paid directly to the student for college fees, purchase of laptop, and academic books",
            "Maximum 2 girl children per family eligible",
            "Renewable every year based on academic progression"
        ],
        "required_documents": [
            "Centralized allotment order to AICTE-approved technical institute",
            "Family Income Certificate from Tahsildar / competent authority (under ₹8 Lakhs)",
            "Aadhaar Card and 10th/12th marksheets",
            "Bonafide certificate signed by College Principal"
        ],
        "official_url": "https://www.aicte-india.org/",
        "is_direct_apply": True,
        "source_name": "AICTE Portal",
        "source_url": "https://www.aicte-india.org/schemes/students-development-schemes/Pragati",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 17,
            "max_age": 28,
            "max_income": 800000,
            "genders": ["Female"],
            "is_gender_mandatory": True,
            "occupations": ["Student"]
        }
    },

    # ==========================================
    # 3. BUSINESS LOANS & MSME FINANCE
    # ==========================================
    {
        "title": "Pradhan Mantri Mudra Yojana (PMMY)",
        "type": "loan",
        "category": "Business",
        "department": "Department of Financial Services, Ministry of Finance",
        "state_applicability": "All India",
        "max_loan_amount": 1000000.0,
        "description": "Refinancing and collateral-free loan program for non-corporate, non-farm small and micro enterprises spanning manufacturing, services, and trading.",
        "benefits": [
            "Shishu loans up to ₹50,000 for early startup working capital",
            "Kishore loans from ₹50,000 to ₹5 Lakh for buying machinery and inventory",
            "Tarun loans up to ₹10 Lakh for established micro enterprises expanding operations",
            "Zero processing fees on Shishu and Kishore loans across public sector banks"
        ],
        "required_documents": [
            "Aadhaar Card / Voter ID / PAN Card",
            "Proof of Business Address and Udyam Registration",
            "Brief Project Report stating machinery/working capital requirements",
            "Bank statement for past 6 months (for Kishore & Tarun)"
        ],
        "official_url": "https://www.mudra.org.in/",
        "is_direct_apply": False,
        "source_name": "National Portal of India",
        "source_url": "https://www.india.gov.in/spotlight/pradhan-mantri-mudra-yojana",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "occupations": ["Business", "Self Employed", "Shopkeeper", "Artisan", "Trader"]
        }
    },
    {
        "title": "Prime Minister's Employment Generation Programme (PMEGP)",
        "type": "loan",
        "category": "Business",
        "department": "Ministry of Micro, Small and Medium Enterprises (MSME) / KVIC",
        "state_applicability": "All India",
        "max_loan_amount": 5000000.0,
        "description": "Major credit-linked subsidy program to generate continuous self-employment opportunities in rural and urban areas through micro-enterprises.",
        "benefits": [
            "Margin money government subsidy between 15% and 35% of project cost",
            "Loans up to ₹50 Lakhs for manufacturing units and ₹20 Lakhs for service sector projects",
            "Entrepreneurship Development Programme (EDP) training included free of cost"
        ],
        "required_documents": [
            "Detailed Project Report (DPR) with cash flow projections",
            "Educational Qualification Certificate (minimum 8th standard pass for projects over ₹10 Lakh)",
            "Aadhaar Card and PAN Card",
            "Caste/Community Certificate (for 25-35% special category subsidy)"
        ],
        "official_url": "https://www.kviconline.gov.in/pmegpeportal/",
        "is_direct_apply": True,
        "source_name": "KVIC Official Portal",
        "source_url": "https://www.kviconline.gov.in/pmegpeportal/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "occupations": ["Business", "Self Employed", "Unemployed Youth", "Artisan"]
        }
    },
    {
        "title": "Credit Guarantee Fund Trust for Micro and Small Enterprises (CGTMSE)",
        "type": "loan",
        "category": "Business",
        "department": "Ministry of MSME and SIDBI",
        "state_applicability": "All India",
        "max_loan_amount": 20000000.0,
        "description": "Enables micro and small enterprises to access collateral-free institutional credit up to ₹2 Crore (and up to ₹5 Crore for select categories) with up to 85% credit guarantee.",
        "benefits": [
            "Zero third-party guarantee and zero collateral security requirements",
            "Up to 85% guarantee cover for women-led enterprises and SC/ST entrepreneurs",
            "Available for both term loans and working capital credit lines"
        ],
        "required_documents": [
            "Udyam MSME Registration Certificate",
            "Audited balance sheets and profit & loss statements for past 2 years",
            "Current account bank statement for past 12 months",
            "Business registration document (Partnership / Private Limited / LLP)"
        ],
        "official_url": "https://www.cgtmse.in/",
        "is_direct_apply": False,
        "source_name": "CGTMSE Portal",
        "source_url": "https://www.cgtmse.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 21,
            "occupations": ["Business", "Self Employed", "Manufacturer", "Service Provider"]
        }
    },
    {
        "title": "Stand-Up India Scheme for Women and SC/ST Entrepreneurs",
        "type": "loan",
        "category": "Business",
        "department": "Department of Financial Services, Ministry of Finance",
        "state_applicability": "All India",
        "max_loan_amount": 10000000.0,
        "description": "Facilitates bank loans between ₹10 Lakh and ₹1 Crore to at least one SC or ST borrower and at least one woman borrower per bank branch for setting up greenfield enterprises.",
        "benefits": [
            "Substantial enterprise financing from ₹10 Lakh up to ₹1 Crore",
            "Margin money requirement capped at maximum 15% with government convergence",
            "Handholding support from SIDBI and Lead District Managers"
        ],
        "required_documents": [
            "Aadhaar Card and Caste Certificate (SC/ST) or Proof of Woman ownership (51%+ stake)",
            "Greenfield enterprise project report and business site document",
            "Pollution control board consent / statutory approvals",
            "PAN Card and promoter bank statements"
        ],
        "official_url": "https://www.standupmitra.in/",
        "is_direct_apply": True,
        "source_name": "Stand-Up Mitra Portal",
        "source_url": "https://www.standupmitra.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "occupations": ["Business", "Self Employed", "Entrepreneur"]
        }
    },
    {
        "title": "PM Street Vendor's AtmaNirbhar Nidhi (PM SVANidhi)",
        "type": "loan",
        "category": "Business",
        "department": "Ministry of Housing and Urban Affairs (MoHUA)",
        "state_applicability": "All India",
        "max_loan_amount": 50000.0,
        "description": "Special micro-credit facility providing affordable working capital loans to urban street vendors to resume their livelihoods with interest subsidies on timely repayment.",
        "benefits": [
            "Initial working capital loan of ₹10,000 without any collateral requirement",
            "Enhanced 2nd tranche of ₹20,000 and 3rd tranche of ₹50,000 on prompt repayments",
            "7% annual interest subsidy credited directly to vendor's bank account",
            "Cashback incentives of up to ₹1,200/year for accepting digital UPI payments"
        ],
        "required_documents": [
            "Certificate of Vending / Letter of Recommendation from Urban Local Body (ULB)",
            "Aadhaar Card",
            "Bank Account Passbook (linked with mobile number)"
        ],
        "official_url": "https://pmsvanidhi.mohua.gov.in/",
        "is_direct_apply": True,
        "source_name": "PM SVANidhi Official Portal",
        "source_url": "https://pmsvanidhi.mohua.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "occupations": ["Street Vendor", "Hawker", "Daily Wage Earner", "Artisan"]
        }
    },
    {
        "title": "New Entrepreneur-cum-Enterprise Development Scheme (NEEDS - Tamil Nadu)",
        "type": "scheme",
        "category": "Business",
        "department": "MSME Department, Government of Tamil Nadu",
        "state_applicability": "Tamil Nadu",
        "max_loan_amount": 50000000.0,
        "description": "Assists educated first-generation entrepreneurs in Tamil Nadu with project cost capital subsidies and interest subvention to establish modern manufacturing or service enterprises.",
        "benefits": [
            "25% capital subsidy on project cost up to a maximum of ₹75 Lakhs",
            "3% interest subvention for the entire repayment tenure of the bank loan",
            "Entrepreneurship training through Entrepreneurship Development and Innovation Institute (EDII)"
        ],
        "required_documents": [
            "Degree / Diploma / ITI educational certificate",
            "Tamil Nadu Nativity Certificate",
            "Detailed Project Report (DPR) with machinery quotations",
            "Community Certificate and Proof of Land/Premises lease"
        ],
        "official_url": "https://msmeonline.tn.gov.in/needs/",
        "is_direct_apply": True,
        "source_name": "Government of Tamil Nadu MSME Portal",
        "source_url": "https://msmeonline.tn.gov.in/needs/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 21,
            "max_age": 45,
            "occupations": ["Business", "Self Employed", "Entrepreneur"]
        }
    },
    {
        "title": "Unemployed Youth Employment Generation Programme (UYEGP - Tamil Nadu)",
        "type": "scheme",
        "category": "Business",
        "department": "MSME Department, Government of Tamil Nadu",
        "state_applicability": "Tamil Nadu",
        "max_loan_amount": 1500000.0,
        "description": "Mitigates unemployment among youth in Tamil Nadu by helping them establish micro manufacturing, service, and retail business units with government back-ended subsidy.",
        "benefits": [
            "25% government subsidy on project cost (up to ₹2.5 Lakh for manufacturing, ₹1.25 Lakh for services, ₹75,000 for retail trade)",
            "Promoter contribution capped at only 5% for special categories and 10% for general categories",
            "No collateral security required for loans up to ₹10 Lakhs under CGTMSE convergence"
        ],
        "required_documents": [
            "Minimum 8th Standard pass educational certificate",
            "Nativity Certificate (resident of Tamil Nadu for past 3+ years)",
            "Family Income Certificate (below ₹5 Lakh per annum)",
            "Quotation for proposed machinery / tools / vehicle"
        ],
        "official_url": "https://msmeonline.tn.gov.in/uyegp/",
        "is_direct_apply": True,
        "source_name": "Tamil Nadu MSME Portal",
        "source_url": "https://msmeonline.tn.gov.in/uyegp/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "max_age": 45,
            "max_income": 500000,
            "occupations": ["Unemployed Youth", "Self Employed", "Business", "Artisan"]
        }
    },
    {
        "title": "Annal Ambedkar Business Champions Scheme (AABCS - Tamil Nadu)",
        "type": "scheme",
        "category": "Business",
        "department": "MSME Department & Adi Dravidar Welfare Department, Tamil Nadu",
        "state_applicability": "Tamil Nadu",
        "max_loan_amount": 30000000.0,
        "description": "Flagship affirmative entrepreneurship scheme providing large capital subsidies and interest relief to Scheduled Caste and Scheduled Tribe founders establishing commercial ventures.",
        "benefits": [
            "35% capital subsidy on machinery and building costs up to ₹1.5 Crore",
            "6% interest subvention for term loans taken from commercial banks or TIIC",
            "Free specialized business mentorship and market linkage support"
        ],
        "required_documents": [
            "Community Certificate (SC / ST)",
            "Nativity Certificate of Tamil Nadu",
            "Detailed Project Report and machinery invoice quotations",
            "Udyam MSME Registration"
        ],
        "official_url": "https://msmeonline.tn.gov.in/",
        "is_direct_apply": True,
        "source_name": "Government of Tamil Nadu MSME Portal",
        "source_url": "https://msmeonline.tn.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "social_categories": ["SC", "ST"],
            "occupations": ["Business", "Self Employed", "Entrepreneur"]
        }
    },

    # ==========================================
    # 4. DAIRY, LIVESTOCK, AGRICULTURE & RURAL
    # ==========================================
    {
        "title": "Kisan Credit Card (KCC) Scheme",
        "type": "loan",
        "category": "Dairy & Agri",
        "department": "Ministry of Agriculture and Farmers Welfare",
        "state_applicability": "All India",
        "max_loan_amount": 300000.0,
        "description": "Single-window institutional revolving credit facility for farmers and dairy/animal husbandry operators to meet cultivation, harvest, and maintenance costs.",
        "benefits": [
            "Revolving crop loan limit up to ₹3 Lakh at nominal 7% interest rate",
            "3% prompt repayment incentive bringing effective interest down to only 4% per annum",
            "Collateral-free credit limit up to ₹1.60 Lakh (extended to ₹2 Lakh for dairy farmers)",
            "Includes built-in national crop insurance coverage and accidental insurance"
        ],
        "required_documents": [
            "Aadhaar Card and Land Record Document (Patta / Chitta / 7-12 extract)",
            "Declaration of cropped area / number of cattle owned",
            "Recent passport size photographs",
            "No-dues certificate from nearby financial institutions"
        ],
        "official_url": "https://pmkisan.gov.in/",
        "is_direct_apply": False,
        "source_name": "Department of Agriculture & Farmers Welfare",
        "source_url": "https://agricoop.gov.in/en/kisan-credit-card-kcc",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "max_age": 75,
            "occupations": ["Farmer", "Dairy Farmer", "Agricultural Laborer"]
        }
    },
    {
        "title": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
        "type": "scheme",
        "category": "Dairy & Agri",
        "department": "Department of Agriculture and Farmers Welfare, Govt. of India",
        "state_applicability": "All India",
        "description": "Central sector scheme that supplements financial needs of all landholding farmers' families in procuring agricultural inputs and domestic obligations.",
        "benefits": [
            "₹6,000 annual direct cash benefit transferred into bank accounts in three equal ₹2,000 installments",
            "Direct Benefit Transfer (DBT) directly through Aadhaar Payment Bridge without intermediaries",
            "Automated grievance redressal and mobile app for tracking installment disbursements"
        ],
        "required_documents": [
            "Aadhaar Card",
            "Land holding revenue records (Patta in farmer's name)",
            "Aadhaar-seeded active bank account passbook"
        ],
        "official_url": "https://pmkisan.gov.in/",
        "is_direct_apply": True,
        "source_name": "PM-KISAN Official Portal",
        "source_url": "https://pmkisan.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "occupations": ["Farmer"]
        }
    },
    {
        "title": "National Livestock Mission (NLM) - Dairy & Small Ruminants",
        "type": "scheme",
        "category": "Dairy & Agri",
        "department": "Department of Animal Husbandry and Dairying, Govt. of India",
        "state_applicability": "All India",
        "max_loan_amount": 5000000.0,
        "description": "Fosters entrepreneurship in livestock breeding, fodder production, and animal husbandry through generous capital subsidies.",
        "benefits": [
            "50% capital subsidy on total project cost up to a maximum of ₹50 Lakhs",
            "Covers establishment of sheep/goat breeding farms, poultry parent farms, and cattle feed silage manufacturing",
            "Subsidies disbursed in two tranches directly to the lending bank account"
        ],
        "required_documents": [
            "Proof of land availability (minimum 1 to 2 acres owned or leased for 5+ years)",
            "Comprehensive Project Report (DPR) certified by chartered engineer / bank",
            "Bank loan sanction letter for remaining non-subsidy component",
            "Aadhaar Card and animal husbandry training certificate"
        ],
        "official_url": "https://nlm.udyamimitra.in/",
        "is_direct_apply": True,
        "source_name": "NLM Udyamimitra Portal",
        "source_url": "https://nlm.udyamimitra.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "occupations": ["Farmer", "Dairy Farmer", "Self Employed", "Business"]
        }
    },
    {
        "title": "Animal Husbandry Infrastructure Development Fund (AHIDF)",
        "type": "loan",
        "category": "Dairy & Agri",
        "department": "Department of Animal Husbandry and Dairying",
        "state_applicability": "All India",
        "max_loan_amount": 100000000.0,
        "description": "Incentivizes private sector, dairy cooperatives, and FPOs to build milk chilling centers, ice cream plants, meat processing units, and animal feed plants.",
        "benefits": [
            "3% interest subvention on term loans for up to 8 years including a 2-year moratorium",
            "Up to 25% credit guarantee cover for eligible borrowing micro and small units under NABSanrakshan",
            "Minimum 10% borrower promoter contribution requirement"
        ],
        "required_documents": [
            "Detailed Project Report (DPR) detailing processing capacity and equipment specifications",
            "Udyam MSME Registration and FSSAI manufacturing license",
            "Audited balance sheets for existing entities / net worth certificates for new promoters",
            "Land title documents and statutory environmental clearances"
        ],
        "official_url": "https://ahidf.udyamimitra.in/",
        "is_direct_apply": True,
        "source_name": "AHIDF Portal",
        "source_url": "https://ahidf.udyamimitra.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 21,
            "occupations": ["Dairy Farmer", "Business", "Farmer"]
        }
    },
    {
        "title": "Tamil Nadu Free Distribution of Milch Cows and Sheep/Goats",
        "type": "scheme",
        "category": "Dairy & Agri",
        "department": "Animal Husbandry Department, Government of Tamil Nadu",
        "state_applicability": "Tamil Nadu",
        "description": "Distributes quality milch crossbred cows or packages of 4 sheep/goats 100% free of cost to poor rural women to secure sustainable household income.",
        "benefits": [
            "100% free provision of productive crossbred milch cows or 4 sheep/goats",
            "Full insurance cover provided for animals at government cost for 3 years",
            "Free veterinary healthcare, artificial insemination, and green fodder development kits"
        ],
        "required_documents": [
            "BPL / Antyodaya Family Ration Card",
            "Grama Sabha / Village Panchayat selection list certification",
            "Aadhaar Card",
            "Declaration that applicant does not own cultivable agricultural land"
        ],
        "official_url": "https://ahvs.tn.gov.in/",
        "is_direct_apply": False,
        "source_name": "Tamil Nadu Animal Husbandry Portal",
        "source_url": "https://ahvs.tn.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "max_age": 60,
            "max_income": 120000,
            "genders": ["Female"],
            "is_gender_mandatory": True,
            "occupations": ["Agricultural Laborer", "Dairy Farmer", "Homemaker", "Farmer"]
        }
    },
    {
        "title": "Pradhan Mantri Matsya Sampada Yojana (PMMSY)",
        "type": "scheme",
        "category": "Dairy & Agri",
        "department": "Department of Fisheries, Ministry of Fisheries, Animal Husbandry and Dairying",
        "state_applicability": "All India",
        "max_loan_amount": 2500000.0,
        "description": "Comprehensive fisheries development scheme supporting fishers, fish farmers, and coastal self-help groups in building ponds, biofloc units, and cold chains.",
        "benefits": [
            "40% government subsidy for general category beneficiaries",
            "60% government subsidy for women and SC/ST beneficiaries",
            "Covers feed mills, insulated transport vehicles, modern motorized boats, and cage aquaculture"
        ],
        "required_documents": [
            "Fisheries Department Registration / Identity Card",
            "Title deed or minimum 7-year lease for land/pond water body",
            "Detailed Project Report",
            "Aadhaar Card and Bank Account details"
        ],
        "official_url": "https://pmmsy.dof.gov.in/",
        "is_direct_apply": True,
        "source_name": "PMMSY Official Portal",
        "source_url": "https://pmmsy.dof.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "occupations": ["Fisherman", "Farmer", "Self Employed", "Business"]
        }
    },
    {
        "title": "Sub-Mission on Agricultural Mechanization (SMAM - Farm Equipment Subsidy)",
        "type": "scheme",
        "category": "Dairy & Agri",
        "department": "Department of Agriculture & Agricultural Engineering Dept TN",
        "state_applicability": "All India",
        "description": "Subsidizes purchase of modern farm machinery including tractors, power weeders, and harvesters for small and marginal farmers.",
        "benefits": [
            "40% to 50% subsidy on procurement cost of approved agricultural implements",
            "Establishment of Custom Hiring Centers (CHCs) with up to 40% financial assistance",
            "Online selection of certified equipment dealers through Agrimachinery portal"
        ],
        "required_documents": [
            "Aadhaar Card",
            "Land Record (Patta / Chitta proving small/marginal farmer status)",
            "Bank Passbook copy",
            "Quotation from authorized agricultural machinery manufacturer"
        ],
        "official_url": "https://agrimachinery.nic.in/",
        "is_direct_apply": True,
        "source_name": "Farmech Official Portal",
        "source_url": "https://agrimachinery.nic.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "occupations": ["Farmer"]
        }
    },

    # ==========================================
    # 5. PERSONAL, SOCIAL WELFARE & WOMEN INCLUSION
    # ==========================================
    {
        "title": "Pradhan Mantri Jan Dhan Yojana (PMJDY) Overdraft Facility",
        "type": "loan",
        "category": "Personal",
        "department": "Department of Financial Services, Ministry of Finance",
        "state_applicability": "All India",
        "max_loan_amount": 10000.0,
        "description": "Financial inclusion program providing zero-balance savings accounts, free RuPay debit cards with ₹2 Lakh accidental insurance, and an overdraft facility of up to ₹10,000.",
        "benefits": [
            "Hassle-free micro-credit overdraft up to ₹10,000 without requiring any collateral",
            "No processing fees or hidden charges",
            "Free RuPay debit card with complimentary accidental death and disability insurance cover"
        ],
        "required_documents": [
            "Aadhaar Card and Mobile Number",
            "Satisfactory operation of PMJDY savings account for at least 6 months"
        ],
        "official_url": "https://pmjdy.gov.in/",
        "is_direct_apply": False,
        "source_name": "PMJDY Official Portal",
        "source_url": "https://pmjdy.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "max_age": 65
        }
    },
    {
        "title": "PM Vishwakarma Scheme (Credit & Toolkits for Traditional Artisans)",
        "type": "loan",
        "category": "Personal",
        "department": "Ministry of Micro, Small and Medium Enterprises",
        "state_applicability": "All India",
        "max_loan_amount": 300000.0,
        "description": "End-to-end holistic assistance for traditional artisans and craftspeople spanning 18 trades (carpenters, blacksmiths, cobblers, tailors) with collateral-free credit and modern toolkits.",
        "benefits": [
            "Collateral-free enterprise loan of ₹1 Lakh (1st tranche) and ₹2 Lakh (2nd tranche) at highly concessional 5% interest rate",
            "₹15,000 digital toolkit e-voucher credited to procure modern tools",
            "Basic and advanced skill training with ₹500/day training stipend and PM Vishwakarma Certificate"
        ],
        "required_documents": [
            "Aadhaar Card",
            "Mobile number linked with Aadhaar",
            "Ration card or family declaration",
            "Trade verification by Gram Panchayat / Urban Local Body"
        ],
        "official_url": "https://pmvishwakarma.gov.in/",
        "is_direct_apply": True,
        "source_name": "PM Vishwakarma Portal",
        "source_url": "https://pmvishwakarma.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "occupations": ["Artisan", "Carpenter", "Blacksmith", "Tailor", "Potter", "Barber", "Cobbler", "Mason"]
        }
    },
    {
        "title": "Kalaignar Magalir Urimai Thittam (Tamil Nadu Women's Basic Rights Scheme)",
        "type": "scheme",
        "category": "Personal",
        "department": "Special Programme Implementation Department, Tamil Nadu",
        "state_applicability": "Tamil Nadu",
        "description": "Recognizes unpaid domestic labor and provides monthly economic autonomy of ₹1,000 to female heads of eligible lower-income households across Tamil Nadu.",
        "benefits": [
            "₹1,000 per month credited directly into beneficiary's bank account on the 15th of every month",
            "Over 1.15 crore eligible women heads of families covered across the state",
            "Transparent electronic registration and biometric card verification"
        ],
        "required_documents": [
            "Tamil Nadu Smart Family Ration Card",
            "Aadhaar Card of the woman applicant",
            "Domestic electricity connection consumer number",
            "Aadhaar-linked bank account passbook"
        ],
        "official_url": "https://kmut.tn.gov.in/",
        "is_direct_apply": True,
        "source_name": "Government of Tamil Nadu Portal",
        "source_url": "https://kmut.tn.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 21,
            "max_age": 65,
            "max_income": 250000,
            "genders": ["Female"],
            "is_gender_mandatory": True
        }
    },
    {
        "title": "Sukanya Samriddhi Yojana (SSY)",
        "type": "scheme",
        "category": "Personal",
        "department": "Ministry of Finance / Department of Posts",
        "state_applicability": "All India",
        "description": "Government-backed high-yield small savings scheme launched under 'Beti Bachao Beti Padhao' to build a dedicated financial fund for the girl child's higher education and marriage.",
        "benefits": [
            "Attractive sovereign-backed interest rate of 8.20% per annum compounded annually",
            "Complete Triple-E (Exempt-Exempt-Exempt) tax exemption under Section 80C of Income Tax Act",
            "Flexible investment starting from minimum ₹250 up to ₹1.5 Lakh per financial year"
        ],
        "required_documents": [
            "Birth Certificate of girl child issued by municipal/panchayat authority",
            "Aadhaar Card and PAN Card of Parent / Legal Guardian",
            "Proof of residence (Electricity bill, Ration card, Passport)"
        ],
        "official_url": "https://www.indiapost.gov.in/",
        "is_direct_apply": False,
        "source_name": "India Post Banking Portal",
        "source_url": "https://www.indiapost.gov.in/Financial/Pages/Content/SSY.aspx",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "genders": ["Female"]
        }
    },
    {
        "title": "Tamil Nadu Differently Abled Self-Employment Loan Assistance",
        "type": "loan",
        "category": "Personal",
        "department": "Welfare of Differently Abled Persons Department, Tamil Nadu",
        "state_applicability": "Tamil Nadu",
        "max_loan_amount": 100000.0,
        "description": "Offers institutional credit linked with government capital subsidies to persons with disabilities to establish petty shops, tailoring, or book-binding self-employment units.",
        "benefits": [
            "33.33% government subsidy on bank loan amount up to a maximum subsidy of ₹25,000",
            "Concessional 4% interest rate on micro-loans routed through District Central Cooperative Banks",
            "Free specialized skill training and raw material supply assistance"
        ],
        "required_documents": [
            "Unique Disability ID (UDID) Card showing 40% or more benchmark disability",
            "Tamil Nadu Nativity Certificate and Income Certificate",
            "Quotation / Trade project estimate from verified vendor",
            "Aadhaar Card and active bank account passbook"
        ],
        "official_url": "https://scd.tn.gov.in/",
        "is_direct_apply": False,
        "source_name": "Commissionerate for Welfare of the Differently Abled",
        "source_url": "https://scd.tn.gov.in/",
        "last_verified_at": datetime.datetime.now(datetime.UTC),
        "is_active": True,
        "eligibility_rules": {
            "min_age": 18,
            "max_age": 55,
            "max_income": 300000
        }
    }
]

def import_data():
    db = SessionLocal()
    try:
        print("Starting Data Ingestion & Normalization...")

        # 1. Normalize and ensure all categories exist
        category_names = sorted(list(set(item["category"] for item in VERIFIED_SCHEMES_AND_LOANS)))
        category_map = {}

        for cat_name in category_names:
            cat = db.query(Category).filter(Category.name.ilike(cat_name)).first()
            if not cat:
                cat = Category(
                    name=cat_name,
                    description=f"Official {cat_name} government schemes and financial assistance programs.",
                    is_active=True
                )
                db.add(cat)
                db.flush()
                print(f"Created category: {cat_name}")
            category_map[cat_name.lower()] = cat.id

        db.commit()

        # 2. Ingest schemes with duplicate detection and provenance preservation
        created_count = 0
        updated_count = 0

        for item in VERIFIED_SCHEMES_AND_LOANS:
            cat_id = category_map.get(item["category"].lower())
            existing = db.query(Scheme).filter(Scheme.title == item["title"]).first()

            if existing:
                # Update existing record with verified fields
                existing.type = item.get("type", "scheme")
                existing.category_id = cat_id
                existing.department = item["department"]
                existing.state_applicability = item.get("state_applicability")
                existing.description = item["description"]
                existing.benefits = item["benefits"]
                existing.required_documents = item["required_documents"]
                existing.official_url = item["official_url"]
                existing.is_direct_apply = item["is_direct_apply"]
                existing.max_loan_amount = item.get("max_loan_amount")
                existing.source_name = item["source_name"]
                existing.source_url = item["source_url"]
                existing.last_verified_at = item["last_verified_at"]
                existing.is_active = item.get("is_active", True)
                existing.eligibility_rules = item.get("eligibility_rules", {})
                updated_count += 1
            else:
                new_scheme = Scheme(
                    title=item["title"],
                    type=item.get("type", "scheme"),
                    category_id=cat_id,
                    department=item["department"],
                    state_applicability=item.get("state_applicability"),
                    description=item["description"],
                    benefits=item["benefits"],
                    required_documents=item["required_documents"],
                    official_url=item["official_url"],
                    is_direct_apply=item["is_direct_apply"],
                    max_loan_amount=item.get("max_loan_amount"),
                    source_name=item["source_name"],
                    source_url=item["source_url"],
                    last_verified_at=item["last_verified_at"],
                    is_active=item.get("is_active", True),
                    eligibility_rules=item.get("eligibility_rules", {})
                )
                db.add(new_scheme)
                created_count += 1

        db.commit()

        total_schemes = db.query(Scheme).count()
        total_categories = db.query(Category).count()

        print("\n================ DATA INGESTION SUMMARY ================")
        print(f"Total Categories in DB: {total_categories}")
        print(f"Schemes Created: {created_count}")
        print(f"Schemes Updated: {updated_count}")
        print(f"Total Published Records in DB: {total_schemes}")
        print("========================================================\n")

    except Exception as e:
        db.rollback()
        print(f"Error during data ingestion: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    import_data()
