"""
Mobile Test Case Generation Framework
Using Direct Gemini API (No AutoGen dependency issues)

Pipeline: Requirements → Test Plan → Strategy → Scenarios → Test Cases → Prioritization → Review

Author: AI Test Automation Framework
Version: 4.0 - Direct Gemini Implementation
"""

import google.generativeai as genai
from typing import Dict
import json
import os
from datetime import datetime
import re

# ============================================================================
# CONFIGURATION - MODIFY THESE VALUES
# ============================================================================

# Your Gemini API Key (Get from: https://aistudio.google.com/app/apikey)
GEMINI_API_KEY = "AIzaSyACCLfAy2hdeEjo7TaGY0LZNITBDrOYvoQ"

# Model to use
MODEL = "gemini-1.5-flash"  # Options: "gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"

# Test query
TEST_QUERY = "test login functionality"

# Platform
PLATFORM = "both"  # Options: "both", "android", "ios"

# Generation settings
TEMPERATURE = 0.7
MAX_RETRIES = 3


# ============================================================================
# CORE TEST CASE GENERATOR CLASS
# ============================================================================

class TestCaseGenerator:
    """Direct Gemini API implementation - no AutoGen"""

    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        """
        Initialize with Gemini API

        Args:
            api_key: Gemini API key
            model: Model name
        """
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)
        self.generation_config = {
            'temperature': TEMPERATURE,
            'top_p': 0.95,
            'top_k': 40,
            'max_output_tokens': 8192,
        }
        print(f"✅ Initialized Gemini API with model: {model}")

    def _call_gemini(self, prompt: str, retry_count: int = 0) -> str:
        """Call Gemini API with retry logic"""
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=self.generation_config
            )
            return response.text
        except Exception as e:
            if retry_count < MAX_RETRIES:
                print(f"   Retrying... ({retry_count + 1}/{MAX_RETRIES})")
                return self._call_gemini(prompt, retry_count + 1)
            raise e

    def _extract_json(self, text: str) -> Dict:
        """Extract JSON from response"""
        # Remove markdown code blocks
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)

        # Find JSON object
        json_match = re.search(r'\{[\s\S]*\}', text)
        if json_match:
            json_str = json_match.group()
            return json.loads(json_str)

        # Try parsing entire text
        return json.loads(text)

    def generate_test_cases(self, nlp_query: str, platform: str = "both") -> Dict:
        """
        Main pipeline: Generate complete test artifacts

        Args:
            nlp_query: Natural language test requirement
            platform: "android", "ios", or "both"

        Returns:
            Dictionary with all generated artifacts
        """

        print(f"\n{'=' * 80}")
        print(f"🎯 TEST CASE GENERATION PIPELINE")
        print(f"{'=' * 80}")
        print(f"Query: {nlp_query}")
        print(f"Platform: {platform}")
        print(f"Model: {MODEL}")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'=' * 80}\n")

        results = {
            "query": nlp_query,
            "platform": platform,
            "model": MODEL,
            "timestamp": datetime.now().isoformat(),
            "requirements": None,
            "test_plan": None,
            "test_strategy": None,
            "test_scenarios": None,
            "test_cases": None,
            "prioritization": None,
            "review": None
        }

        # STEP 1: Requirements Understanding
        print("📋 STEP 1/7: Understanding Requirements...")
        print("-" * 80)
        try:
            prompt = f"""You are an expert test requirements analyst for mobile applications.

Analyze this mobile app test requirement: "{nlp_query}"
Target Platform: {platform}

Extract and structure all requirements. Return ONLY a valid JSON object with this structure:
{{
    "feature_name": "Feature name",
    "feature_description": "Detailed description",
    "business_requirements": ["requirement1", "requirement2"],
    "functional_requirements": ["req1", "req2"],
    "non_functional_requirements": {{
        "performance": ["perf1"],
        "security": ["sec1"],
        "usability": ["usab1"]
    }},
    "scope": {{
        "in_scope": ["item1", "item2"],
        "out_of_scope": ["item1"]
    }},
    "user_stories": [
        {{
            "id": "US_001",
            "story": "As a user, I want to...",
            "acceptance_criteria": ["criteria1", "criteria2"]
        }}
    ],
    "assumptions": ["assumption1"],
    "dependencies": ["dependency1"]
}}

Return ONLY valid JSON, no other text."""

            response = self._call_gemini(prompt)
            results["requirements"] = self._extract_json(response)
            print(f"✅ Feature: {results['requirements'].get('feature_name', 'Generated')}")
            print(f"   User Stories: {len(results['requirements'].get('user_stories', []))}")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["requirements"] = {"error": str(e)}
            return results

        # STEP 2: Test Plan Creation
        print("\n📝 STEP 2/7: Creating Test Plan...")
        print("-" * 80)
        try:
            prompt = f"""You are a test planning expert for mobile applications.

Create a comprehensive test plan based on these requirements:
{json.dumps(results["requirements"], indent=2)[:1500]}

Return ONLY a valid JSON object with this structure:
{{
    "test_objectives": ["objective1", "objective2"],
    "test_scope": {{
        "features_to_test": ["feature1"],
        "features_not_to_test": ["feature1"]
    }},
    "test_approach": "Description",
    "test_levels": ["unit", "integration", "system"],
    "test_types": ["functional", "non-functional"],
    "entry_criteria": ["criteria1"],
    "exit_criteria": ["criteria1"],
    "test_environment": {{
        "platforms": ["android", "ios"],
        "devices": ["device1"],
        "os_versions": ["version1"]
    }},
    "test_data_requirements": {{
        "test_accounts": ["valid_user"],
        "test_data": ["data1"]
    }},
    "risks_and_mitigation": [
        {{
            "risk": "risk description",
            "impact": "High",
            "mitigation": "mitigation strategy"
        }}
    ],
    "timeline": "Estimated timeline",
    "resources_required": ["resource1"]
}}

Return ONLY valid JSON, no other text."""

            response = self._call_gemini(prompt)
            results["test_plan"] = self._extract_json(response)
            print(f"✅ Objectives: {len(results['test_plan'].get('test_objectives', []))}")
            print(f"   Test Types: {len(results['test_plan'].get('test_types', []))}")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["test_plan"] = {"error": str(e)}

        # STEP 3: Test Strategy Definition
        print("\n🎯 STEP 3/7: Defining Test Strategy...")
        print("-" * 80)
        try:
            prompt = f"""You are a test strategy expert for mobile applications.

Define test strategy based on this test plan:
{json.dumps(results["test_plan"], indent=2)[:1500]}

Return ONLY a valid JSON object with this structure:
{{
    "strategy_overview": "Overall strategy",
    "testing_methodology": "Agile",
    "test_design_techniques": [
        {{
            "technique": "Equivalence Partitioning",
            "application": "Where to apply",
            "rationale": "Why this technique"
        }}
    ],
    "automation_strategy": {{
        "automation_scope": "What to automate",
        "automation_tools": ["Appium"],
        "automation_framework": "Framework approach",
        "automation_coverage_target": "80%"
    }},
    "test_execution_strategy": {{
        "execution_approach": "Parallel",
        "test_cycles": ["cycle1"],
        "regression_strategy": "Regression strategy"
    }},
    "test_metrics": [
        {{
            "metric": "Test Coverage",
            "description": "Description",
            "target": "95%"
        }}
    ]
}}

Return ONLY valid JSON, no other text."""

            response = self._call_gemini(prompt)
            results["test_strategy"] = self._extract_json(response)
            print(f"✅ Methodology: {results['test_strategy'].get('testing_methodology', 'Defined')}")
            print(f"   Techniques: {len(results['test_strategy'].get('test_design_techniques', []))}")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["test_strategy"] = {"error": str(e)}

        # STEP 4: Test Scenarios Creation
        print("\n📊 STEP 4/7: Creating Test Scenarios...")
        print("-" * 80)
        try:
            prompt = f"""You are a test scenarios expert for mobile applications.

Create detailed test scenarios based on this strategy:
{json.dumps(results["test_strategy"], indent=2)[:1500]}

Create 6-10 comprehensive scenarios covering positive, negative, edge cases, security, and performance.

Return ONLY a valid JSON object with this structure:
{{
    "test_scenarios": [
        {{
            "scenario_id": "TS_001",
            "scenario_name": "Valid Login Success",
            "scenario_description": "Test successful login with valid credentials",
            "test_objective": "Verify user can login successfully",
            "priority": "Critical",
            "test_type": "Positive",
            "preconditions": ["App is installed", "User account exists"],
            "test_flow": [
                "Launch application",
                "Navigate to login screen",
                "Enter valid credentials",
                "Tap login button",
                "Verify successful login"
            ],
            "expected_results": ["User logged in", "Home screen displayed"],
            "platforms": ["android", "ios"]
        }}
    ],
    "scenario_coverage_matrix": {{
        "requirements_covered": ["REQ_001"],
        "user_stories_covered": ["US_001"]
    }}
}}

Return ONLY valid JSON, no other text."""

            response = self._call_gemini(prompt)
            results["test_scenarios"] = self._extract_json(response)
            scenarios = results['test_scenarios'].get('test_scenarios', [])
            print(f"✅ Scenarios: {len(scenarios)} created")

            # Count by type
            type_count = {}
            for s in scenarios:
                t = s.get('test_type', 'Unknown')
                type_count[t] = type_count.get(t, 0) + 1
            print(f"   By Type: {type_count}")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["test_scenarios"] = {"error": str(e)}

        # STEP 5: Test Cases Generation
        print("\n🧪 STEP 5/7: Generating Test Cases...")
        print("-" * 80)
        try:
            prompt = f"""You are a test case generation expert for mobile automation.

Generate detailed, executable test cases from these scenarios:
{json.dumps(results["test_scenarios"], indent=2)[:2000]}

Generate 10-15 comprehensive test cases with complete automation details.

Return ONLY a valid JSON object with this structure:
{{
    "test_cases": [
        {{
            "test_case_id": "TC_001",
            "test_case_name": "Login with Valid Credentials",
            "related_scenario": "TS_001",
            "test_objective": "Verify successful login",
            "description": "Test login with valid username and password",
            "priority": "Critical",
            "test_type": "Positive",
            "test_level": "System",
            "preconditions": ["User is logged out", "App on login screen"],
            "test_data": {{
                "username": "test@example.com",
                "password": "Test@123"
            }},
            "test_steps": [
                {{
                    "step_number": 1,
                    "action": "Tap on username field",
                    "test_data": "",
                    "expected_result": "Keyboard appears, cursor in username field",
                    "screenshot": "yes"
                }},
                {{
                    "step_number": 2,
                    "action": "Enter username",
                    "test_data": "test@example.com",
                    "expected_result": "Username displayed in field",
                    "screenshot": "yes"
                }}
            ],
            "expected_outcome": "User successfully logged in, home screen displayed",
            "postconditions": ["User is logged in"],
            "automation_feasibility": "Yes",
            "element_identifiers": {{
                "username_field": {{
                    "android": "com.app:id/username",
                    "ios": "//XCUIElementTypeTextField[@name='username']",
                    "accessibility_id": "username_input"
                }},
                "password_field": {{
                    "android": "com.app:id/password",
                    "ios": "//XCUIElementTypeSecureTextField[@name='password']",
                    "accessibility_id": "password_input"
                }},
                "login_button": {{
                    "android": "com.app:id/login_btn",
                    "ios": "//XCUIElementTypeButton[@name='Login']",
                    "accessibility_id": "login_button"
                }}
            }},
            "platform_specific_notes": {{
                "android": "Wait for keyboard animation",
                "ios": "Keyboard may take 500ms to appear"
            }},
            "tags": ["login", "authentication", "smoke"],
            "estimated_execution_time": "2 minutes",
            "business_impact": "High",
            "technical_complexity": "Medium",
            "defect_detection_likelihood": "High",
            "execution_frequency": "Every Build"
        }}
    ]
}}

Return ONLY valid JSON, no other text."""

            response = self._call_gemini(prompt)
            results["test_cases"] = self._extract_json(response)
            test_cases = results['test_cases'].get('test_cases', [])
            print(f"✅ Test Cases: {len(test_cases)} generated")

            # Count by priority
            priority_count = {}
            for tc in test_cases:
                p = tc.get('priority', 'Unknown')
                priority_count[p] = priority_count.get(p, 0) + 1
            print(f"   By Priority: {priority_count}")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["test_cases"] = {"error": str(e)}

        # STEP 6: Test Case Prioritization
        print("\n🎖️  STEP 6/7: Prioritizing Test Cases...")
        print("-" * 80)
        try:
            prompt = f"""You are a test case prioritization expert using multi-criteria decision analysis.

Analyze and prioritize these test cases:
{json.dumps(results["test_cases"], indent=2)[:2500]}

Use these criteria weights:
- Business Impact: 25%
- Defect Detection Likelihood: 20%
- Technical Complexity: 15%
- Execution Frequency: 15%
- Automation Feasibility: 10%
- Code Coverage: 10%
- Customer Usage: 5%

Return ONLY a valid JSON object with this structure:
{{
    "prioritization_summary": {{
        "total_test_cases": 10,
        "prioritization_method": "Hybrid MCDA",
        "criteria_weights": {{
            "business_impact": 0.25,
            "defect_likelihood": 0.20,
            "technical_complexity": 0.15,
            "execution_frequency": 0.15,
            "automation_feasibility": 0.10,
            "code_coverage": 0.10,
            "customer_usage": 0.05
        }}
    }},
    "prioritized_test_cases": [
        {{
            "test_case_id": "TC_001",
            "test_case_name": "Test name",
            "original_priority": "High",
            "calculated_priority": "Critical",
            "priority_score": 9.2,
            "priority_rank": 1,
            "criteria_scores": {{
                "business_impact": {{
                    "score": 10,
                    "weight": 0.25,
                    "weighted_score": 2.5,
                    "rationale": "Login is critical path"
                }}
            }},
            "risk_rating": "Critical",
            "recommended_execution_order": 1,
            "execution_phase": "Smoke",
            "recommended_automation": "Immediate",
            "priority_justification": "Critical user journey with high business impact"
        }}
    ],
    "execution_recommendations": {{
        "smoke_suite": ["TC_001", "TC_002"],
        "sanity_suite": ["TC_001", "TC_002", "TC_003"],
        "regression_suite": ["TC_001", "TC_002", "TC_003", "TC_004"],
        "immediate_automation": ["TC_001", "TC_002"],
        "phase1_automation": ["TC_003", "TC_004"],
        "phase2_automation": ["TC_007"],
        "manual_only": []
    }},
    "test_suites": [
        {{
            "suite_name": "Critical Path Tests",
            "suite_type": "Smoke",
            "test_cases": ["TC_001", "TC_002"],
            "estimated_execution_time": "5 minutes",
            "execution_frequency": "Every build",
            "automation_status": "100% automated"
        }}
    ],
    "priority_distribution": {{
        "critical": 3,
        "high": 5,
        "medium": 2,
        "low": 0
    }},
    "optimization_suggestions": [
        "Automate all critical priority tests first",
        "Run smoke suite on every build"
    ]
}}

Return ONLY valid JSON, no other text."""

            response = self._call_gemini(prompt)
            results["prioritization"] = self._extract_json(response)
            prior_summary = results['prioritization'].get('prioritization_summary', {})
            print(f"✅ Method: {prior_summary.get('prioritization_method', 'MCDA')}")
            print(f"   Total Cases: {prior_summary.get('total_test_cases', 0)}")

            exec_recs = results['prioritization'].get('execution_recommendations', {})
            print(f"   Smoke Suite: {len(exec_recs.get('smoke_suite', []))} tests")
            print(f"   Immediate Automation: {len(exec_recs.get('immediate_automation', []))} tests")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["prioritization"] = {"error": str(e)}

        # STEP 7: Comprehensive Review
        print("\n🔍 STEP 7/7: Comprehensive Review...")
        print("-" * 80)
        try:
            prompt = f"""You are a senior test case reviewer and quality expert.

Review all generated test artifacts and provide comprehensive feedback.

Test Cases Summary:
{json.dumps(results.get("test_cases", {}), indent=2)[:1500]}

Prioritization Summary:
{json.dumps(results.get("prioritization", {}), indent=2)[:1500]}

Return ONLY a valid JSON object with this structure:
{{
    "review_summary": {{
        "review_date": "{datetime.now().strftime('%Y-%m-%d')}",
        "reviewer": "TestCaseReviewer Agent",
        "overall_status": "Approved",
        "overall_score": 88
    }},
    "requirements_review": {{
        "completeness_score": 90,
        "clarity_score": 88,
        "strengths": ["Comprehensive requirements", "Clear user stories"],
        "issues": [],
        "recommendations": ["Add more edge cases"]
    }},
    "test_plan_review": {{
        "comprehensiveness_score": 90,
        "feasibility_score": 92,
        "strengths": ["Well-defined scope"],
        "recommendations": ["Include performance targets"]
    }},
    "test_cases_review": {{
        "quality_score": 90,
        "completeness_score": 88,
        "automation_readiness_score": 92,
        "strengths": [
            "Clear step-by-step instructions",
            "Comprehensive element identifiers",
            "Platform-specific notes included"
        ],
        "issues": [],
        "recommendations": [
            "Add more negative test cases",
            "Include accessibility testing"
        ],
        "test_cases_by_priority": {{
            "critical": 3,
            "high": 5,
            "medium": 2,
            "low": 0
        }}
    }},
    "prioritization_review": {{
        "methodology_score": 92,
        "criteria_relevance_score": 90,
        "practicality_score": 88,
        "strengths": [
            "Comprehensive multi-criteria analysis",
            "Clear prioritization rationale"
        ],
        "recommendations": [
            "Validate criteria weights with stakeholders"
        ]
    }},
    "coverage_analysis": {{
        "requirements_coverage": "92%",
        "user_stories_coverage": "88%",
        "uncovered_areas": []
    }},
    "final_recommendations": [
        "Add edge case scenarios",
        "Include performance testing",
        "Enhance security testing coverage"
    ]
}}

Return ONLY valid JSON, no other text."""

            response = self._call_gemini(prompt)
            results["review"] = self._extract_json(response)
            review_summary = results['review'].get('review_summary', {})
            print(f"✅ Status: {review_summary.get('overall_status', 'Completed')}")
            print(f"   Overall Score: {review_summary.get('overall_score', 'N/A')}/100")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["review"] = {"error": str(e)}

        print(f"\n{'=' * 80}")
        print("✅ PIPELINE COMPLETED!")
        print(f"{'=' * 80}\n")

        return results

    def save_results(self, results: Dict, output_dir: str = "test_cases") -> str:
        """Save generated test cases to files"""
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        query_slug = results["query"].replace(" ", "_")[:30]

        # Save complete results
        filename = f"{output_dir}/{query_slug}_{timestamp}_complete.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        print(f"💾 Complete results: {filename}")

        # Save individual artifacts
        artifacts = ["requirements", "test_plan", "test_strategy", "test_scenarios",
                     "test_cases", "prioritization", "review"]

        for artifact in artifacts:
            if results.get(artifact) and not results[artifact].get('error'):
                artifact_file = f"{output_dir}/{query_slug}_{timestamp}_{artifact}.json"
                with open(artifact_file, 'w', encoding='utf-8') as f:
                    json.dump(results[artifact], f, indent=2, ensure_ascii=False)
                print(f"💾 {artifact.replace('_', ' ').title()}: {artifact_file}")

        return filename

    def display_summary(self, result: Dict):
        """Display summary"""
        print("\n" + "=" * 80)
        print("📊 GENERATION SUMMARY")
        print("=" * 80)

        # Test Cases
        if result.get('test_cases') and not result['test_cases'].get('error'):
            test_cases = result['test_cases'].get('test_cases', [])
            print(f"\n🧪 TEST CASES: {len(test_cases)}")
            for i, tc in enumerate(test_cases[:3], 1):
                print(f"  {i}. {tc.get('test_case_id')}: {tc.get('test_case_name')}")
                print(f"     Priority: {tc.get('priority')} | Automation: {tc.get('automation_feasibility')}")
            if len(test_cases) > 3:
                print(f"  ... and {len(test_cases) - 3} more")

        # Prioritization
        if result.get('prioritization') and not result['prioritization'].get('error'):
            print(f"\n🎖️  PRIORITIZATION:")
            exec_recs = result['prioritization'].get('execution_recommendations', {})
            print(f"  Smoke Suite: {len(exec_recs.get('smoke_suite', []))} tests")
            print(f"  Immediate Automation: {len(exec_recs.get('immediate_automation', []))} tests")

            priority_dist = result['prioritization'].get('priority_distribution', {})
            print(f"  Distribution: {priority_dist}")

        # Review
        if result.get('review') and not result['review'].get('error'):
            print(f"\n🔍 QUALITY REVIEW:")
            summary = result['review'].get('review_summary', {})
            print(f"  Status: {summary.get('overall_status')}")
            print(f"  Score: {summary.get('overall_score')}/100")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main execution"""

    if GEMINI_API_KEY == "your-gemini-api-key-here":
        print("\n" + "=" * 80)
        print("❌ ERROR: API Key Not Set")
        print("=" * 80)
        print("\nGet your FREE Gemini API key:")
        print("https://aistudio.google.com/app/apikey")
        print("\nThen set: GEMINI_API_KEY = \"your-actual-key\"\n")
        return

    print("\n" + "=" * 80)
    print("🚀 Test Case Generator - Direct Gemini API")
    print("=" * 80)
    print(f"\nModel: {MODEL}")
    print(f"Query: {TEST_QUERY}")
    print(f"Platform: {PLATFORM}\n")
    print("=" * 80)

    try:
        # Initialize
        print("\n⏳ Initializing...")
        generator = TestCaseGenerator(api_key=GEMINI_API_KEY, model=MODEL)

        # Generate
        print("⏳ Generating test artifacts (90-180 seconds)...\n")
        result = generator.generate_test_cases(TEST_QUERY, PLATFORM)

        # Save
        print("\n💾 Saving results...")
        filename = generator.save_results(result)

        # Summary
        generator.display_summary(result)

        print(f"\n{'=' * 80}")
        print("✅ COMPLETE!")
        print(f"{'=' * 80}")
        print(f"\nMain file: {os.path.basename(filename)}")
        print("\nPipeline Steps:")
        print("  ✅ 1. Requirements Understanding")
        print("  ✅ 2. Test Plan Creation")
        print("  ✅ 3. Test Strategy Definition")
        print("  ✅ 4. Test Scenarios Generation")
        print("  ✅ 5. Test Cases Generation")
        print("  ✅ 6. Test Case Prioritization")
        print("  ✅ 7. Comprehensive Review")
        print("=" * 80 + "\n")

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Check API key")
        print("2. Verify internet connection")
        print("3. Try: pip install --upgrade google-generativeai")
        print(f"4. Try different model: gemini-1.5-flash or gemini-pro\n")


if __name__ == "__main__":
    main()