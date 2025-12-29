# Test Examples for AI Project Risk Management System

## 🧪 Example Inputs for Testing

### Example 1: Basic E-commerce Platform (Low-Medium Risk)
**Use this for standard testing:**

```
AI-Powered E-commerce Platform with Real-time Inventory Management

Project Description:
We are developing a comprehensive e-commerce platform that uses AI for inventory management, 
personalized product recommendations, and dynamic pricing. The platform will integrate with 
multiple payment gateways, shipping providers, and include a mobile app for iOS and Android.

Key Features:
- AI-powered product recommendations
- Real-time inventory tracking
- Multi-payment gateway integration
- Mobile applications (iOS and Android)
- Admin dashboard for merchants
- Customer review and rating system

Timeline: 12 months
Budget: $2.5 million
Team Size: 25 developers
Technology Stack: React, Node.js, PostgreSQL, AWS, TensorFlow
```

---

### Example 2: High-Risk Financial System (May Trigger Crisis Management)
**Use this to test conditional crisis management agent (risk > 75):**

```
Blockchain-Based Decentralized Finance (DeFi) Trading Platform

Project Description:
We are building a decentralized finance platform that allows users to trade cryptocurrencies, 
stake tokens, and participate in liquidity pools. The platform will include smart contracts 
on Ethereum and Polygon networks, with cross-chain bridge functionality.

Key Features:
- Smart contract-based trading
- Cross-chain asset transfers
- Liquidity pool management
- Yield farming protocols
- Mobile wallet application
- Real-time market data integration

Timeline: 8 months (aggressive)
Budget: $5 million
Team Size: 15 developers (understaffed)
Technology Stack: Solidity, Web3.js, React Native, Ethereum, Polygon
Regulatory Concerns: High - SEC compliance, KYC/AML requirements
Market Volatility: Extreme cryptocurrency market conditions
```

---

### Example 3: Technology-Heavy Project (May Trigger Schedule Optimization)
**Use this to test schedule optimization agent (delay > 60%):**

```
Enterprise AI-Powered Supply Chain Optimization System

Project Description:
A complex supply chain management system using machine learning for demand forecasting, 
route optimization, and warehouse automation. The system integrates with 50+ vendor APIs, 
uses IoT sensors for real-time tracking, and includes predictive maintenance algorithms.

Key Features:
- ML-based demand forecasting
- Real-time GPS tracking with IoT sensors
- Warehouse automation with robotics
- Integration with 50+ vendor systems
- Predictive maintenance for fleet
- Multi-warehouse inventory management
- Custom ERP integration

Timeline: 18 months (tight schedule)
Budget: $8 million
Team Size: 40 developers across 5 teams
Technology Stack: Python, TensorFlow, Kubernetes, Microservices, MongoDB, Kafka
Complexity: Very High - Multiple third-party integrations
Current Status: 3 months behind schedule, 2 critical dependencies delayed
```

---

### Example 4: Healthcare AI System (Regulatory Focus)
**Use this to test regulatory risk analysis:**

```
AI-Powered Medical Diagnosis Assistant Platform

Project Description:
A healthcare AI platform that assists doctors in diagnosing diseases using medical imaging, 
patient history analysis, and symptom matching. The system will process X-rays, MRIs, CT scans 
using deep learning models and provide diagnostic recommendations.

Key Features:
- Medical image analysis (X-ray, MRI, CT scan)
- Patient history analysis
- Symptom matching algorithm
- Integration with Electronic Health Records (EHR)
- HIPAA-compliant data storage
- Real-time diagnostic recommendations

Timeline: 24 months
Budget: $12 million
Team Size: 60 developers and medical professionals
Technology Stack: Python, PyTorch, DICOM processing, HIPAA-compliant cloud infrastructure
Regulatory Requirements: FDA approval, HIPAA compliance, medical device certification
```

---

### Example 5: Simple SaaS Application (Quick Test)
**Use this for a quick test:**

```
Cloud-Based Project Management SaaS Platform

Project Description:
A web-based project management tool with task tracking, team collaboration, 
time tracking, and reporting features. The platform will offer freemium model 
with premium subscriptions.

Key Features:
- Task and project management
- Team collaboration tools
- Time tracking
- Reporting and analytics
- Mobile app
- Third-party integrations (Slack, Jira, GitHub)

Timeline: 6 months
Budget: $500,000
Team Size: 8 developers
Technology Stack: React, Node.js, PostgreSQL, AWS
```

---

### Example 6: Complex Multi-Cloud Migration (High Risk)
**Use this to test multiple risk categories:**

```
Enterprise Multi-Cloud Migration and Digital Transformation

Project Description:
Migrating a legacy monolithic application serving 10 million users from on-premises 
infrastructure to multi-cloud (AWS, Azure, GCP) with microservices architecture. 
The project includes data migration, application refactoring, and implementing DevOps practices.

Key Features:
- Migration of 500+ servers
- Database migration (Oracle to PostgreSQL)
- Microservices architecture implementation
- CI/CD pipeline setup
- Multi-cloud deployment
- Zero-downtime migration strategy
- Legacy system integration during transition

Timeline: 36 months
Budget: $25 million
Team Size: 100+ developers and engineers
Technology Stack: Kubernetes, Docker, Terraform, AWS, Azure, GCP, PostgreSQL
Current Challenges: 
- Legacy system dependencies
- Data migration complexity
- Vendor lock-in concerns
- Budget overruns already at 15%
- Regulatory compliance (GDPR, SOC 2)
```

---

## 🎯 Testing Scenarios

### Scenario A: Test Basic Functionality
**Input:** Use Example 1 (Basic E-commerce Platform)
**Expected:** 
- All agents run successfully
- Risk score between 30-60
- Normal report generation
- No conditional agents triggered

### Scenario B: Test Crisis Management Agent
**Input:** Use Example 2 (High-Risk Financial System)
**Expected:**
- Risk score > 75
- Crisis Management Agent triggered
- Emergency mitigation plan generated
- High-risk warnings displayed

### Scenario C: Test Schedule Optimization Agent
**Input:** Use Example 3 (Technology-Heavy Project)
**Expected:**
- Delay probability > 60%
- Schedule Optimization Agent triggered
- Timeline compression strategies provided
- Resource reallocation recommendations

### Scenario D: Test Memory System
**Input:** Use Example 5 (Simple SaaS Application)
**Steps:**
1. Run analysis first time (should miss cache)
2. Run same analysis again (should hit exact match)
3. Run similar but slightly different input (should hit semantic match)

### Scenario E: Test All Features
**Input:** Use Example 6 (Complex Multi-Cloud Migration)
**Expected:**
- High risk scores across all categories
- Financial analysis shows budget concerns
- Technology analysis shows complexity risks
- May trigger both crisis and schedule agents
- Comprehensive report with all sections

---

## 📝 Quick Test Input (Copy-Paste Ready)

**Simplest test input:**

```
AI-Powered Customer Support Chatbot Platform

A cloud-based customer support system using natural language processing to handle 
customer inquiries, ticket routing, and sentiment analysis. The platform integrates 
with popular CRM systems and provides analytics dashboards.

Timeline: 9 months
Budget: $1.2 million
Technology: Python, FastAPI, React, PostgreSQL, OpenAI API
```

---

## 🔍 What to Check After Running

1. **Memory System:**
   - Check sidebar for memory statistics
   - Run same query twice to see exact match
   - Run similar query to see semantic match

2. **Visualizations:**
   - Risk heatmap should display
   - Delay gauge should show probability
   - Timeline chart should show risks

3. **Export Functions:**
   - Test PDF export button
   - Test DOCX export button
   - Test PPTX export button

4. **Conditional Agents:**
   - For high-risk projects, check for Crisis Management section
   - For high-delay projects, check for Schedule Optimization section

5. **Report Sections:**
   - Executive Summary
   - Risk Breakdown (with visualizations)
   - Project Tracking (with gauge)
   - Financial Analysis (if applicable)
   - Technology Analysis (if applicable)
   - Recommendations
   - Final Risk Score

---

## 💡 Tips for Testing

1. **Start Simple:** Begin with Example 1 or 5 for basic functionality
2. **Test Memory:** Run the same query multiple times to see caching
3. **Test Conditionals:** Use Examples 2 and 3 to trigger special agents
4. **Check Visualizations:** Ensure all charts render correctly
5. **Test Exports:** Download reports in different formats
6. **Monitor Progress:** Watch the workflow progress indicators

---

## 🐛 If Something Doesn't Work

1. **Check API Keys:** Ensure GROQ_API_KEY is set in .env
2. **Check Dependencies:** Run `pip install -r requirements.txt`
3. **Check Logs:** Look at terminal output for errors
4. **Memory Issues:** Delete `./chroma_db` folder to reset memory
5. **Import Errors:** Ensure all new modules are in correct directories

---

**Happy Testing! 🚀**

