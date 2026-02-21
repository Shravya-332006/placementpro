import json
from datetime import datetime

class PlacementBot:
    def __init__(self):
        # Company Eligibility Criteria Database
        self.companies = {
            "tcs": {
                "name": "Tata Consultancy Services",
                "tenth_percentage": 60,
                "twelfth_percentage": 60,
                "cgpa": 7.0,
                "backlogs": 0,
                "eligible_branches": ["CSE", "ISE", "ECE", "IT"],
                "passout_year": [2026],
                "cutoff_date": "2026-03-25",
                "positions": "Systems Engineer",
                "package": "3.6 LPA"
            },
            "infosys": {
                "name": "Infosys",
                "tenth_percentage": 65,
                "twelfth_percentage": 65,
                "cgpa": 7.0,
                "backlogs": 0,
                "eligible_branches": ["CSE", "ISE", "ECE", "IT", "MECH"],
                "passout_year": [2026],
                "cutoff_date": "2026-04-10",
                "positions": "Infosys Certified Associate",
                "package": "3.8 LPA"
            },
            "wipro": {
                "name": "Wipro",
                "tenth_percentage": 60,
                "twelfth_percentage": 60,
                "cgpa": 6.5,
                "backlogs": 0,
                "eligible_branches": ["CSE", "ISE", "ECE", "IT"],
                "passout_year": [2026],
                "cutoff_date": "2026-03-30",
                "positions": "Project Engineer",
                "package": "3.5 LPA"
            },
            "accenture": {
                "name": "Accenture",
                "tenth_percentage": 55,
                "twelfth_percentage": 55,
                "cgpa": 6.0,
                "backlogs": 0,
                "eligible_branches": ["CSE", "ISE", "ECE", "IT", "CIVIL"],
                "passout_year": [2026],
                "cutoff_date": "2026-04-05",
                "positions": "Analyst",
                "package": "3.4 LPA"
            },
            "cognizant": {
                "name": "Cognizant",
                "tenth_percentage": 60,
                "twelfth_percentage": 60,
                "cgpa": 6.5,
                "backlogs": 0,
                "eligible_branches": ["CSE", "ISE", "IT"],
                "passout_year": [2026],
                "cutoff_date": "2026-03-20",
                "positions": "Programmer Trainee",
                "package": "3.3 LPA"
            }
        }

        # FAQ Knowledge Base
        self.faqs = {
            "cutoff": "The general cutoff for Tier-1 companies is 7.5 CGPA with no active backlogs.",
            "date": "The next placement drive is scheduled for March 15th, 2026.",
            "resume": "You can use the Resume Wizard in your dashboard to generate a college-standard PDF.",
            "contact": "You can reach the TPO office at tpo@yit.edu.in or visit the 4th floor, Gulmohar Building.",
            "help": "I can check your eligibility for companies or answer placement FAQs. Try 'Check my eligibility' or ask about specific companies!",
            "companies": f"We have {len(self.companies)} companies in our drive: {', '.join([c['name'] for c in self.companies.values()])}",
            "package": "Our placement packages range from 3.3 LPA to 4.5 LPA depending on company and role."
        }

    def check_eligibility(self, student_data):
        """
        Check student eligibility for all companies
        
        student_data = {
            'name': str,
            'branch': str,
            'tenth_percentage': float,
            'twelfth_percentage': float,
            'cgpa': float,
            'backlogs': int,
            'passout_year': int
        }
        """
        results = []
        today = datetime.now()

        for company_code, criteria in self.companies.items():
            eligible = True
            reasons = []

            # Check 10th percentage
            if student_data['tenth_percentage'] < criteria['tenth_percentage']:
                eligible = False
                reasons.append(f"10th %: {student_data['tenth_percentage']}% < {criteria['tenth_percentage']}% required")

            # Check 12th percentage
            if student_data['twelfth_percentage'] < criteria['twelfth_percentage']:
                eligible = False
                reasons.append(f"12th %: {student_data['twelfth_percentage']}% < {criteria['twelfth_percentage']}% required")

            # Check CGPA
            if student_data['cgpa'] < criteria['cgpa']:
                eligible = False
                reasons.append(f"CGPA: {student_data['cgpa']} < {criteria['cgpa']} required")

            # Check backlogs
            if student_data['backlogs'] > criteria['backlogs']:
                eligible = False
                reasons.append(f"Active backlogs: {student_data['backlogs']} > {criteria['backlogs']} allowed")

            # Check branch
            if student_data['branch'].upper() not in criteria['eligible_branches']:
                eligible = False
                reasons.append(f"Branch: {student_data['branch']} not eligible. Eligible: {', '.join(criteria['eligible_branches'])}")

            # Check passout year
            if student_data['passout_year'] not in criteria['passout_year']:
                eligible = False
                reasons.append(f"Passout year: {student_data['passout_year']} not matching {criteria['passout_year']}")

            # Check cutoff date
            cutoff = datetime.strptime(criteria['cutoff_date'], "%Y-%m-%d")
            if today > cutoff:
                eligible = False
                reasons.append(f"Registration deadline {criteria['cutoff_date']} has passed")

            results.append({
                'company': criteria['name'],
                'company_code': company_code,
                'eligible': eligible,
                'reasons': reasons if not eligible else ["✅ All criteria met!"],
                'package': criteria['package'],
                'position': criteria['positions'],
                'cutoff_date': criteria['cutoff_date']
            })

        return results

    def format_eligibility_result(self, results):
        """Format eligibility results into a readable message"""
        eligible_companies = [r for r in results if r['eligible']]
        ineligible_companies = [r for r in results if not r['eligible']]

        message = f"📊 **ELIGIBILITY REPORT**\n\n"
        
        if eligible_companies:
            message += f"✅ **You are eligible for {len(eligible_companies)} companies:**\n\n"
            for result in eligible_companies:
                message += f"🏢 **{result['company']}**\n"
                message += f"   Position: {result['position']}\n"
                message += f"   Package: {result['package']}\n"
                message += f"   Registration Deadline: {result['cutoff_date']}\n\n"
        else:
            message += "❌ **Unfortunately, you are not eligible for any companies yet.**\n\n"

        if ineligible_companies:
            message += f"⚠️ **Not Eligible ({len(ineligible_companies)} companies):**\n\n"
            for result in ineligible_companies[:3]:  # Show first 3
                message += f"❌ **{result['company']}**\n"
                message += f"   Reason: {result['reasons'][0]}\n\n"

        return message

    def format_company_details(self, company_code, criteria):
        """Format detailed company information"""
        message = f"\n🏢 **{criteria['name']}**\n\n"
        message += f"📍 **Position:** {criteria['positions']}\n"
        message += f"💰 **Package:** {criteria['package']}\n"
        message += f"📅 **Registration Deadline:** {criteria['cutoff_date']}\n\n"
        
        message += f"**✔️ Eligibility Criteria:**\n"
        message += f"  • 10th Percentage: ≥ {criteria['tenth_percentage']}%\n"
        message += f"  • 12th Percentage: ≥ {criteria['twelfth_percentage']}%\n"
        message += f"  • CGPA: ≥ {criteria['cgpa']}\n"
        message += f"  • Active Backlogs: {criteria['backlogs']} (no backlogs allowed)\n"
        message += f"  • Eligible Branches: {', '.join(criteria['eligible_branches'])}\n"
        message += f"  • Passout Year: {criteria['passout_year'][0]}\n\n"
        
        message += f"💡 **Tip:** To check if you're eligible, send your details in this format:\n"
        message += f"`eligibility | CSE | 75 | 85 | 8.0 | 0 | 2026`\n"
        
        return message

    def get_response(self, user_query):
        """Process user query - supports FAQs and eligibility checks"""
        query = user_query.lower().strip()

        # Parse eligibility data if provided (CHECK THIS FIRST!)
        if '|' in query:
            try:
                parts = [p.strip() for p in query.split('|')]
                if len(parts) >= 7:
                    student_data = {
                        'branch': parts[1],
                        'tenth_percentage': float(parts[2]),
                        'twelfth_percentage': float(parts[3]),
                        'cgpa': float(parts[4]),
                        'backlogs': int(parts[5]),
                        'passout_year': int(parts[6])
                    }
                    
                    results = self.check_eligibility(student_data)
                    return self.format_eligibility_result(results)
            except (IndexError, ValueError) as e:
                return f"❌ Error parsing data: {str(e)}. Please use the format:\n`eligibility | CSE | 75 | 85 | 8.5 | 0 | 2026`"

        # Check for eligibility check request (if no pipe data provided)
        if any(word in query for word in ['eligibility', 'eligible', 'check my', 'am i eligible', 'check eligibility']):
            return "📋 To check your eligibility, please provide the following:\n\n1. Your branch (CSE/ISE/ECE/IT/MECH)\n2. 10th percentage\n3. 12th percentage\n4. Current CGPA\n5. Number of active backlogs\n6. Expected passout year\n\nType them in the format:\n`eligibility | CSE | 75 | 85 | 8.5 | 0 | 2026`"

        # Check for company name queries
        for company_code, company_data in self.companies.items():
            if company_code in query or company_data['name'].lower() in query:
                return self.format_company_details(company_code, company_data)

        # FAQ responses
        for key in self.faqs:
            if key in query:
                return self.faqs[key]

        # Default help message
        return "🤖 I can help with:\n\n1. **Check Eligibility**: Type 'check my eligibility'\n2. **Company Info**: Ask about TCS, Infosys, Wipro, Accenture, Cognizant (e.g., 'TCS')\n3. **FAQs**: Ask about dates, cutoffs, packages, resume, contact info\n\nHow can I help?"

# Initialize the bot instance
placement_bot = PlacementBot()
