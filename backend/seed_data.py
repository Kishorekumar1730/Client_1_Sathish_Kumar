import datetime

from app.db.database import SessionLocal
from app.db.models import Category, Scheme

db = SessionLocal()

# Ensure basic categories exist
categories = ["Housing", "Students", "Business", "Dairy & Agri"]
for cat_name in categories:
    if not db.query(Category).filter(Category.name == cat_name).first():
        db.add(Category(name=cat_name, description=f"{cat_name} programs"))
db.commit()

# Seed 3 highly verified schemes
schemes_data = [
    {
        "title": "Pradhan Mantri Awas Yojana (PMAY) - Urban",
        "category": "Housing",
        "department": "Ministry of Housing and Urban Affairs",
        "description": "A flagship Mission by Government of India being implemented by Ministry of Housing and Urban Affairs (MoHUA) ensures a pucca house to all eligible urban households.",
        "benefits": ["Interest subsidy on home loans", "Direct financial assistance for house construction"],
        "required_documents": ["Aadhar Card", "Income Proof", "Property Documents"],
        "official_url": "https://pmaymis.gov.in/",
        "is_direct_apply": True,
        "source_name": "National Portal of India",
        "source_url": "https://www.india.gov.in/spotlight/pradhan-mantri-awas-yojana-urban",
        "last_verified_at": datetime.datetime.utcnow(),
        "is_active": True,
        "eligibility_rules": {"max_income": 1800000}
    },
    {
        "title": "Pradhan Mantri Mudra Yojana (PMMY)",
        "category": "Business",
        "department": "Ministry of Finance",
        "description": "A scheme to provide loans up to 10 lakh to the non-corporate, non-farm small/micro enterprises.",
        "benefits": ["Collateral free loans up to 10 Lakhs", "Flexible repayment options"],
        "required_documents": ["Aadhar Card", "Business Registration", "Project Report"],
        "official_url": "https://www.mudra.org.in/",
        "is_direct_apply": False,
        "source_name": "National Portal of India",
        "source_url": "https://www.india.gov.in/spotlight/pradhan-mantri-mudra-yojana",
        "last_verified_at": datetime.datetime.utcnow(),
        "is_active": True,
        "eligibility_rules": {"min_age": 18}
    },
    {
        "title": "Kisan Credit Card (KCC)",
        "category": "Dairy & Agri",
        "department": "Ministry of Agriculture and Farmers Welfare",
        "description": "Provides adequate and timely credit support from the banking system under a single window with flexible and simplified procedure to the farmers for their cultivation and other needs.",
        "benefits": ["Short term credit limit for crops", "Post-harvest expenses"],
        "required_documents": ["Aadhar Card", "Land holding details", "Passport size photograph"],
        "official_url": "https://pmkisan.gov.in/",
        "is_direct_apply": False,
        "source_name": "Department of Agriculture & Farmers Welfare",
        "source_url": "https://agricoop.gov.in/en/kisan-credit-card-kcc",
        "last_verified_at": datetime.datetime.utcnow(),
        "is_active": True,
        "eligibility_rules": {"occupations": ["Farmer", "Agriculture"]}
    }
]

for s in schemes_data:
    cat = db.query(Category).filter(Category.name == s["category"]).first()
    if not db.query(Scheme).filter(Scheme.title == s["title"]).first():
        new_scheme = Scheme(
            title=s["title"],
            category_id=cat.id if cat else None,
            department=s["department"],
            description=s["description"],
            benefits=s["benefits"],
            required_documents=s["required_documents"],
            official_url=s["official_url"],
            is_direct_apply=s["is_direct_apply"],
            source_name=s["source_name"],
            source_url=s["source_url"],
            last_verified_at=s["last_verified_at"],
            is_active=s["is_active"],
            eligibility_rules=s["eligibility_rules"]
        )
        db.add(new_scheme)

db.commit()
print("Data seeded successfully!")
