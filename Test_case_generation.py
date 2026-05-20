import autogen
from typing import List, Dict, Optional
import json
import os
from datetime import datetime
import re
import asyncio

# ============================================================================
# CONFIGURATION - MODIFY THESE VALUES
# ============================================================================

# Your Gemini API Key
GEMINI_API_KEY = "AIzaSyACCLfAy2hdeEjo7TaGY0LZNITBDrOYvoQ"

# Use the correct model name format for AutoGen + Gemini
MODEL = "gemini-2.0-flash-exp"  # Use the experimental model that works with AutoGen

# Test query
TEST_QUERY = "test login functionality"

# Platform
PLATFORM = "both"  # Options: "both", "android", "ios"


# ============================================================================
# CORE TEST CASE GENERATOR CLASS
# ============================================================================

class TestCaseGenerator:
    """Main orchestrator for test case generation from NLP queries"""

    def __init__(self, api_key: str, model: str = "gemini-2.0-flash-exp"):
        """
        Initialize the test case generator with Gemini API

        Args:
            api_key: Gemini API key
            model: Model to use (gemini-2.0-flash-exp recommended for AutoGen)
        """

        # FIXED: Use the same configuration as your working script
        self.config_list = [{
            'model': model,
            'api_key': api_key,
            'api_type': 'google'
        }]

        self.llm_config = {
            "config_list": self.config_list,
            "temperature": 0.1,  # Lower temperature for more consistent JSON output
            "timeout": 120
        }

        print(f"✅ Configured Gemini API with model: {model}")
        self._initialize_agents()

    def _initialize_agents(self):
        """Initialize all AutoGen agents with concise prompts"""

        # Agent 1: Requirements Understanding
        self.requirements_agent = autogen.AssistantAgent(
            name="RequirementsAnalyst",
            system_message="""You are a test requirements analyst. Analyze the test request and return a JSON object with:
- feature_name
- feature_description
- business_requirements (list)
- functional_requirements (list)
- user_stories (list with id, story, acceptance_criteria)
- scope (in_scope and out_of_scope lists)

Return ONLY valid JSON, no other text.""",
            llm_config=self.llm_config,
        )

        # Agent 2: Test Plan Creation
        self.test_plan_agent = autogen.AssistantAgent(
            name="TestPlanCreator",
            system_message="""You are a test planner. Create a test plan JSON with:
- test_objectives (list)
- test_scope (features_to_test, features_not_to_test)
- test_types (list)
- test_levels (list)
- test_environment (platforms, devices, os_versions)
- risks_and_mitigation (list with risk, impact, mitigation)

Return ONLY valid JSON, no other text.""",
            llm_config=self.llm_config,
        )

        # Agent 3: Test Strategy Definition
        self.test_strategy_agent = autogen.AssistantAgent(
            name="TestStrategist",
            system_message="""You are a test strategist. Create strategy JSON with:
- testing_methodology
- test_design_techniques (list with technique, application, rationale)
- automation_strategy (scope, tools, coverage_target)
- test_metrics (list with metric, description, target)

Return ONLY valid JSON, no other text.""",
            llm_config=self.llm_config,
        )

        # Agent 4: Test Scenarios Creation
        self.test_scenarios_agent = autogen.AssistantAgent(
            name="TestScenariosCreator",
            system_message="""You are a test scenarios expert. Create JSON with test_scenarios array containing:
- scenario_id, scenario_name, scenario_description
- test_objective, priority, test_type
- preconditions, test_flow, expected_results
- platforms

Create 5-8 comprehensive scenarios covering positive, negative, edge cases.
Return ONLY valid JSON, no other text.""",
            llm_config=self.llm_config,
        )

        # Agent 5: Test Cases Generation
        self.testcase_agent = autogen.AssistantAgent(
            name="TestCaseGenerator",
            system_message="""You are a test case generator. Create JSON with test_cases array containing:
- test_case_id, test_case_name, description
- priority, test_type, test_level
- preconditions, test_data
- test_steps (array with step_number, action, test_data, expected_result)
- element_identifiers (android, ios, accessibility_id for each element)
- automation_feasibility
- business_impact, technical_complexity, defect_detection_likelihood, execution_frequency

Generate 8-12 detailed test cases with element identifiers for automation.
Return ONLY valid JSON, no other text.""",
            llm_config=self.llm_config,
        )

        # Agent 6: Test Case Prioritization
        self.prioritization_agent = autogen.AssistantAgent(
            name="TestPrioritizationExpert",
            system_message="""You are a prioritization expert. Analyze test cases and create JSON with:
- prioritization_summary (total_test_cases, prioritization_method, criteria_weights)
- prioritized_test_cases (array with test_case_id, priority_score, priority_rank, criteria_scores, risk_rating, execution_phase, recommended_automation)
- execution_recommendations (smoke_suite, sanity_suite, regression_suite, immediate_automation, phase1_automation, manual_only)
- test_suites (array with suite_name, suite_type, test_cases, estimated_execution_time)
- priority_distribution (critical, high, medium, low counts)

Use these criteria weights: business_impact(0.25), defect_likelihood(0.20), technical_complexity(0.15), execution_frequency(0.15), automation_feasibility(0.10), code_coverage(0.10), customer_usage(0.05)

Return ONLY valid JSON, no other text.""",
            llm_config=self.llm_config,
        )

        # Agent 7: Test Case Review
        self.review_agent = autogen.AssistantAgent(
            name="TestCaseReviewer",
            system_message="""You are a quality reviewer. Review artifacts and create JSON with:
- review_summary (overall_status, overall_score)
- requirements_review (completeness_score, strengths, recommendations)
- test_cases_review (quality_score, automation_readiness_score, strengths, recommendations)
- prioritization_review (methodology_score, strengths, recommendations)
- coverage_analysis (requirements_coverage, user_stories_coverage)
- final_recommendations (list)

Return ONLY valid JSON, no other text.""",
            llm_config=self.llm_config,
        )

        # User Proxy - FIXED: Proper configuration
        self.user_proxy = autogen.UserProxyAgent(
            name="User",
            human_input_mode="NEVER",
            max_consecutive_auto_reply=0,
            code_execution_config=False,
        )

        print("✅ All agents initialized successfully")

    async def generate_test_cases(self, nlp_query: str, platform: str = "both") -> Dict:
        """
        Main pipeline: 7 steps including prioritization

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
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'=' * 80}\n")

        results = {
            "query": nlp_query,
            "platform": platform,
            "timestamp": datetime.now().isoformat(),
            "requirements": None,
            "test_plan": None,
            "test_strategy": None,
            "test_scenarios": None,
            "test_cases": None,
            "prioritization": None,
            "review": None
        }

        # STEP 1: Requirements
        print("📋 STEP 1/7: Understanding Requirements...")
        print("-" * 80)
        try:
            # FIXED: Use async initiate_chat
            requirements_result = await self.user_proxy.a_initiate_chat(
                self.requirements_agent,
                message=f'Analyze mobile app test: "{nlp_query}" for platform: {platform}. Return JSON only.',
                max_turns=1
            )
            requirements_text = requirements_result.chat_history[-1]['content']
            results["requirements"] = self._extract_json(requirements_text)
            print(f"✅ Requirements: {results['requirements'].get('feature_name', 'Generated')}")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["requirements"] = {"error": str(e)}

        if results["requirements"].get("error"):
            print("\n❌ Failed at Step 1. Stopping pipeline.")
            return results

        # STEP 2: Test Plan
        print("\n📝 STEP 2/7: Creating Test Plan...")
        print("-" * 80)
        try:
            req_summary = json.dumps(results["requirements"], indent=2)[:800]
            test_plan_result = await self.user_proxy.a_initiate_chat(
                self.test_plan_agent,
                message=f'Create test plan for: {req_summary}. Return JSON only.',
                max_turns=1
            )
            test_plan_text = test_plan_result.chat_history[-1]['content']
            results["test_plan"] = self._extract_json(test_plan_text)
            print(f"✅ Test Plan: {len(results['test_plan'].get('test_objectives', []))} objectives")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["test_plan"] = {"error": str(e)}

        # STEP 3: Test Strategy
        print("\n🎯 STEP 3/7: Defining Test Strategy...")
        print("-" * 80)
        try:
            plan_summary = json.dumps(results["test_plan"], indent=2)[:800]
            test_strategy_result = await self.user_proxy.a_initiate_chat(
                self.test_strategy_agent,
                message=f'Define test strategy for: {plan_summary}. Return JSON only.',
                max_turns=1
            )
            test_strategy_text = test_strategy_result.chat_history[-1]['content']
            results["test_strategy"] = self._extract_json(test_strategy_text)
            print(f"✅ Strategy: {results['test_strategy'].get('testing_methodology', 'Defined')}")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["test_strategy"] = {"error": str(e)}

        # STEP 4: Test Scenarios
        print("\n📊 STEP 4/7: Creating Test Scenarios...")
        print("-" * 80)
        try:
            strategy_summary = json.dumps(results["test_strategy"], indent=2)[:800]
            test_scenarios_result = await self.user_proxy.a_initiate_chat(
                self.test_scenarios_agent,
                message=f'Create test scenarios for: {strategy_summary}. Return JSON only.',
                max_turns=1
            )
            test_scenarios_text = test_scenarios_result.chat_history[-1]['content']
            results["test_scenarios"] = self._extract_json(test_scenarios_text)
            scenarios = results['test_scenarios'].get('test_scenarios', [])
            print(f"✅ Scenarios: {len(scenarios)} created")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["test_scenarios"] = {"error": str(e)}

        # STEP 5: Test Cases
        print("\n🧪 STEP 5/7: Generating Test Cases...")
        print("-" * 80)
        try:
            scenarios_summary = json.dumps(results["test_scenarios"], indent=2)[:1200]
            testcase_result = await self.user_proxy.a_initiate_chat(
                self.testcase_agent,
                message=f'Generate detailed test cases with element identifiers for: {scenarios_summary}. Return JSON only.',
                max_turns=1
            )
            testcase_text = testcase_result.chat_history[-1]['content']
            results["test_cases"] = self._extract_json(testcase_text)
            test_cases = results['test_cases'].get('test_cases', [])
            print(f"✅ Test Cases: {len(test_cases)} generated")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["test_cases"] = {"error": str(e)}

        # STEP 6: Prioritization
        print("\n🎖️  STEP 6/7: Prioritizing Test Cases...")
        print("-" * 80)
        try:
            tc_summary = json.dumps(results["test_cases"], indent=2)[:1500]
            prioritization_result = await self.user_proxy.a_initiate_chat(
                self.prioritization_agent,
                message=f'Prioritize these test cases using multi-criteria analysis: {tc_summary}. Return JSON only.',
                max_turns=1
            )
            prioritization_text = prioritization_result.chat_history[-1]['content']
            results["prioritization"] = self._extract_json(prioritization_text)
            prior_summary = results['prioritization'].get('prioritization_summary', {})
            print(f"✅ Prioritization: {prior_summary.get('total_test_cases', 0)} cases analyzed")

            exec_recs = results['prioritization'].get('execution_recommendations', {})
            print(f"   - Smoke Suite: {len(exec_recs.get('smoke_suite', []))} tests")
            print(f"   - Immediate Automation: {len(exec_recs.get('immediate_automation', []))} tests")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["prioritization"] = {"error": str(e)}

        # STEP 7: Review
        print("\n🔍 STEP 7/7: Comprehensive Review...")
        print("-" * 80)
        try:
            review_input = {
                "test_cases": str(results.get("test_cases", {}))[:1000],
                "prioritization": str(results.get("prioritization", {}))[:1000]
            }
            review_summary = json.dumps(review_input, indent=2)[:1200]
            review_result = await self.user_proxy.a_initiate_chat(
                self.review_agent,
                message=f'Review these artifacts: {review_summary}. Return JSON only.',
                max_turns=1
            )
            review_text = review_result.chat_history[-1]['content']
            results["review"] = self._extract_json(review_text)
            review_summary_data = results['review'].get('review_summary', {})
            print(f"✅ Review: {review_summary_data.get('overall_status', 'Completed')}")
            print(f"   Overall Score: {review_summary_data.get('overall_score', 'N/A')}/100")
        except Exception as e:
            print(f"⚠️  Error: {str(e)[:150]}")
            results["review"] = {"error": str(e)}

        print(f"\n{'=' * 80}")
        print("✅ PIPELINE COMPLETED!")
        print(f"{'=' * 80}\n")

        return results

    def _extract_json(self, text: str) -> Dict:
        """Extract JSON from agent response"""
        try:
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
        except json.JSONDecodeError as e:
            print(f"⚠️  JSON parsing error: {e}")
            return {"error": f"JSON parsing failed: {str(e)}", "raw_text": text[:500]}

    def save_results(self, results: Dict, output_dir: str = "test_cases") -> str:
        """Save generated test cases to files"""
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        query_slug = results["query"].replace(" ", "_")[:30]

        # Save complete results
        filename = f"{output_dir}/{query_slug}_{timestamp}_complete.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        print(f"💾 Complete results saved to: {filename}")

        # Save individual artifacts
        artifacts = {
            "requirements": "requirements",
            "test_plan": "test_plan",
            "test_strategy": "test_strategy",
            "test_scenarios": "test_scenarios",
            "test_cases": "test_cases",
            "prioritization": "prioritization",
            "review": "review"
        }

        for key, name in artifacts.items():
            if results.get(key) and not results[key].get('error'):
                artifact_filename = f"{output_dir}/{query_slug}_{timestamp}_{name}.json"
                with open(artifact_filename, 'w', encoding='utf-8') as f:
                    json.dump(results[key], f, indent=2, ensure_ascii=False)
                print(f"💾 {name.replace('_', ' ').title()} saved to: {artifact_filename}")

        return filename

    def display_summary(self, result: Dict):
        """Display a summary of generated test artifacts"""
        print("\n" + "=" * 80)
        print("📊 GENERATION SUMMARY")
        print("=" * 80)

        print(f"\n🎯 Query: {result['query']}")
        print(f"🖥️  Platform: {result['platform']}")
        print(f"⏰ Generated: {result['timestamp']}")

        # Test Cases Summary
        if result.get('test_cases') and not result['test_cases'].get('error'):
            tc_data = result['test_cases']
            test_cases = tc_data.get('test_cases', [])
            print(f"\n{'=' * 80}")
            print(f"🧪 TEST CASES: {len(test_cases)} generated")
            print(f"{'=' * 80}")

            for i, tc in enumerate(test_cases[:3], 1):
                print(f"\n{i}. {tc.get('test_case_id', 'N/A')}: {tc.get('test_case_name', 'N/A')}")
                print(f"   Priority: {tc.get('priority', 'N/A')} | Type: {tc.get('test_type', 'N/A')}")
                print(f"   Automation: {tc.get('automation_feasibility', 'N/A')}")
                steps = tc.get('test_steps', [])
                print(f"   Steps: {len(steps)}")

            if len(test_cases) > 3:
                print(f"\n... and {len(test_cases) - 3} more test cases")

        # Prioritization Summary
        if result.get('prioritization') and not result['prioritization'].get('error'):
            prior = result['prioritization']
            print(f"\n{'=' * 80}")
            print("🎖️  PRIORITIZATION")
            print(f"{'=' * 80}")

            prior_summary = prior.get('prioritization_summary', {})
            print(f"Method: {prior_summary.get('prioritization_method', 'N/A')}")

            priority_dist = prior.get('priority_distribution', {})
            if priority_dist:
                print(f"\nPriority Distribution:")
                for priority, count in priority_dist.items():
                    print(f"  {priority.title()}: {count}")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

async def main():
    """Main execution function - FIXED: Now uses async"""

    # Validate API key
    if GEMINI_API_KEY == "your-gemini-api-key-here" or not GEMINI_API_KEY:
        print("\n" + "=" * 80)
        print("❌ ERROR: API Key Not Configured")
        print("=" * 80)
        print("\nPlease set your Gemini API key:")
        print("   GEMINI_API_KEY = \"your-actual-api-key\"")
        print("\nGet your FREE API key from:")
        print("   https://aistudio.google.com/app/apikey")
        print("\n" + "=" * 80 + "\n")
        return

    # Display configuration
    print("\n" + "=" * 80)
    print("🚀 AutoGen Test Case Generator - Gemini API (FIXED)")
    print("=" * 80)
    print(f"\n📝 Configuration:")
    print(f"   Model: {MODEL}")
    print(f"   Platform: {PLATFORM}")
    print(f"   Test Query: {TEST_QUERY}")
    print(f"\n{'=' * 80}\n")

    try:
        # Initialize generator
        print("⏳ Initializing AI agents...")
        generator = TestCaseGenerator(api_key=GEMINI_API_KEY, model=MODEL)
        print("✅ All 7 agents initialized successfully\n")

        # Generate test cases
        print("⏳ Starting test case generation pipeline...")
        print("   Expected time: 90-180 seconds\n")

        result = await generator.generate_test_cases(TEST_QUERY, PLATFORM)

        # Save results
        print("\n💾 Saving results...")
        filename = generator.save_results(result)

        # Display summary
        generator.display_summary(result)

        # Final message
        print(f"\n{'=' * 80}")
        print("✅ COMPLETE!")
        print(f"{'=' * 80}")
        print(f"\n📁 Output Location: test_cases/")
        print(f"   Main file: {os.path.basename(filename)}")
        print(f"\n{'=' * 80}")
        print("Pipeline Steps:")
        print("  ✅ 1. Requirements Understanding")
        print("  ✅ 2. Test Plan Creation")
        print("  ✅ 3. Test Strategy Definition")
        print("  ✅ 4. Test Scenarios Generation")
        print("  ✅ 5. Test Cases Generation")
        print("  ✅ 6. Test Case Prioritization")
        print("  ✅ 7. Comprehensive Review")
        print(f"{'=' * 80}\n")

    except Exception as e:
        print(f"\n{'=' * 80}")
        print(f"❌ ERROR: {str(e)}")
        print(f"{'=' * 80}")
        print("\nTroubleshooting Steps:")
        print("1. Verify your API key is correct")
        print("2. Check internet connection")
        print("3. Try changing MODEL to 'gemini-1.5-pro'")
        print("4. Ensure you have the latest packages:")
        print("   pip install --upgrade pyautogen google-generativeai")
        print(f"\n{'=' * 80}\n")


if __name__ == "__main__":
    # FIXED: Run async main function properly
    asyncio.run(main())