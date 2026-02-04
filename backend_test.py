"""
AI Operations Assistant - Backend Testing Suite
Tests all components: Tools, LLM, Agents, and End-to-End workflows
"""
import sys
import os
import json
import asyncio
from datetime import datetime

# Add backend to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from dotenv import load_dotenv
load_dotenv('backend/.env')

# Import components to test
from tools.weather_tool import weather_tool
from tools.news_tool import news_tool
from llm.gemini_client import GeminiClient, run_async
from agents.planner_agent import planner_agent
from agents.executor_agent import executor_agent
from agents.verifier_agent import verifier_agent
from main import AIOperationsAssistant


class AIOperationsBackendTester:
    """Comprehensive backend testing for AI Operations Assistant"""
    
    def __init__(self):
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []
        self.assistant = AIOperationsAssistant()
    
    def log_test(self, name: str, success: bool, details: str = "", error: str = ""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
        
        result = {
            "test_name": name,
            "success": success,
            "details": details,
            "error": error,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details:
            print(f"    Details: {details}")
        if error:
            print(f"    Error: {error}")
    
    def test_weather_tool(self):
        """Test Weather API integration"""
        print("\n🌤️  Testing Weather Tool...")
        
        try:
            # Test valid city
            result = weather_tool.execute("London")
            
            if result.get("success"):
                temp = result.get("temperature")
                city = result.get("city")
                description = result.get("description")
                
                self.log_test(
                    "Weather Tool - Valid City (London)",
                    True,
                    f"City: {city}, Temp: {temp}°C, Weather: {description}"
                )
            else:
                self.log_test(
                    "Weather Tool - Valid City (London)",
                    False,
                    error=result.get("error", "Unknown error")
                )
            
            # Test invalid city
            invalid_result = weather_tool.execute("InvalidCityName12345")
            if not invalid_result.get("success"):
                self.log_test(
                    "Weather Tool - Invalid City Handling",
                    True,
                    "Correctly handled invalid city"
                )
            else:
                self.log_test(
                    "Weather Tool - Invalid City Handling",
                    False,
                    error="Should have failed for invalid city"
                )
                
        except Exception as e:
            self.log_test("Weather Tool - Exception Handling", False, error=str(e))
    
    def test_news_tool(self):
        """Test News API integration"""
        print("\n📰 Testing News Tool...")
        
        try:
            # Test technology news
            result = news_tool.execute("technology")
            
            if result.get("success"):
                articles = result.get("articles", [])
                total = result.get("total_results", 0)
                
                self.log_test(
                    "News Tool - Technology Query",
                    True,
                    f"Found {len(articles)} articles, Total available: {total}"
                )
                
                # Check article structure
                if articles and len(articles) > 0:
                    article = articles[0]
                    has_title = bool(article.get("title"))
                    has_source = bool(article.get("source"))
                    
                    self.log_test(
                        "News Tool - Article Structure",
                        has_title and has_source,
                        f"Title: {has_title}, Source: {has_source}"
                    )
            else:
                self.log_test(
                    "News Tool - Technology Query",
                    False,
                    error=result.get("error", "Unknown error")
                )
            
            # Test headlines
            headlines_result = news_tool.execute("headlines")
            if headlines_result.get("success"):
                self.log_test(
                    "News Tool - Headlines Query",
                    True,
                    f"Found {len(headlines_result.get('articles', []))} headlines"
                )
            else:
                self.log_test(
                    "News Tool - Headlines Query",
                    False,
                    error=headlines_result.get("error", "Unknown error")
                )
                
        except Exception as e:
            self.log_test("News Tool - Exception Handling", False, error=str(e))
    
    def test_gemini_client(self):
        """Test Gemini LLM client"""
        print("\n🧠 Testing Gemini LLM Client...")
        
        try:
            client = GeminiClient("You are a helpful assistant.")
            
            # Test basic text generation
            response = run_async(client.generate("What is 2+2?", "test_session"))
            
            if response and len(response.strip()) > 0:
                self.log_test(
                    "Gemini Client - Text Generation",
                    True,
                    f"Response length: {len(response)} chars"
                )
            else:
                self.log_test(
                    "Gemini Client - Text Generation",
                    False,
                    error="Empty or no response"
                )
            
            # Test JSON generation
            json_response = run_async(client.generate_json(
                'Create a JSON object with "name": "test" and "value": 42',
                "test_json_session"
            ))
            
            if isinstance(json_response, dict) and "name" in json_response:
                self.log_test(
                    "Gemini Client - JSON Generation",
                    True,
                    f"JSON keys: {list(json_response.keys())}"
                )
            else:
                self.log_test(
                    "Gemini Client - JSON Generation",
                    False,
                    error=f"Invalid JSON response: {json_response}"
                )
                
        except Exception as e:
            self.log_test("Gemini Client - Exception Handling", False, error=str(e))
    
    def test_planner_agent(self):
        """Test Planner Agent"""
        print("\n📋 Testing Planner Agent...")
        
        try:
            # Test weather planning
            plan = planner_agent.create_plan("What is the weather in Paris?")
            
            if isinstance(plan, dict) and "steps" in plan:
                steps = plan.get("steps", [])
                has_weather_step = any(
                    step.get("tool") == "weather" for step in steps
                )
                
                self.log_test(
                    "Planner Agent - Weather Task",
                    has_weather_step,
                    f"Generated {len(steps)} steps, Weather tool: {has_weather_step}"
                )
            else:
                self.log_test(
                    "Planner Agent - Weather Task",
                    False,
                    error=f"Invalid plan structure: {plan}"
                )
            
            # Test news planning
            news_plan = planner_agent.create_plan("Get me the latest tech news")
            
            if isinstance(news_plan, dict) and "steps" in news_plan:
                news_steps = news_plan.get("steps", [])
                has_news_step = any(
                    step.get("tool") == "news" for step in news_steps
                )
                
                self.log_test(
                    "Planner Agent - News Task",
                    has_news_step,
                    f"Generated {len(news_steps)} steps, News tool: {has_news_step}"
                )
            else:
                self.log_test(
                    "Planner Agent - News Task",
                    False,
                    error=f"Invalid news plan structure: {news_plan}"
                )
                
        except Exception as e:
            self.log_test("Planner Agent - Exception Handling", False, error=str(e))
    
    def test_executor_agent(self):
        """Test Executor Agent"""
        print("\n⚡ Testing Executor Agent...")
        
        try:
            # Create a simple plan to execute
            test_plan = {
                "task_summary": "Get weather for London",
                "steps": [
                    {
                        "step_number": 1,
                        "action": "Get current weather for London",
                        "tool": "weather",
                        "tool_input": "London",
                        "expected_output": "Weather data for London"
                    }
                ],
                "final_output_format": "Weather information"
            }
            
            # Execute the plan
            execution_result = executor_agent.execute_plan(test_plan)
            
            if isinstance(execution_result, dict) and "steps" in execution_result:
                steps = execution_result.get("steps", [])
                overall_status = execution_result.get("overall_status")
                
                success_count = sum(1 for step in steps if step.get("status") == "success")
                
                self.log_test(
                    "Executor Agent - Plan Execution",
                    overall_status == "success",
                    f"Executed {len(steps)} steps, {success_count} successful, Status: {overall_status}"
                )
                
                # Check individual step
                if steps:
                    first_step = steps[0]
                    step_success = first_step.get("status") == "success"
                    step_output = first_step.get("output", {})
                    
                    self.log_test(
                        "Executor Agent - Weather Step",
                        step_success,
                        f"Step status: {first_step.get('status')}, Has output: {bool(step_output)}"
                    )
            else:
                self.log_test(
                    "Executor Agent - Plan Execution",
                    False,
                    error=f"Invalid execution result: {execution_result}"
                )
                
        except Exception as e:
            self.log_test("Executor Agent - Exception Handling", False, error=str(e))
    
    def test_verifier_agent(self):
        """Test Verifier Agent"""
        print("\n✔️  Testing Verifier Agent...")
        
        try:
            # Create mock execution results
            mock_execution = {
                "task_summary": "Get weather for London",
                "steps": [
                    {
                        "step_number": 1,
                        "action": "Get weather for London",
                        "status": "success",
                        "tool_used": "weather",
                        "output": {
                            "success": True,
                            "city": "London",
                            "temperature": 15,
                            "description": "cloudy"
                        }
                    }
                ],
                "overall_status": "success"
            }
            
            # Verify and synthesize
            verification = verifier_agent.verify_and_synthesize(
                "What is the weather in London?",
                mock_execution
            )
            
            if isinstance(verification, dict):
                has_final_response = bool(verification.get("final_response"))
                verification_status = verification.get("verification_status")
                
                self.log_test(
                    "Verifier Agent - Verification",
                    has_final_response,
                    f"Status: {verification_status}, Has response: {has_final_response}"
                )
                
                # Check response quality
                final_response = verification.get("final_response", "")
                mentions_london = "london" in final_response.lower()
                mentions_weather = any(word in final_response.lower() 
                                     for word in ["weather", "temperature", "cloudy"])
                
                self.log_test(
                    "Verifier Agent - Response Quality",
                    mentions_london and mentions_weather,
                    f"Mentions London: {mentions_london}, Mentions weather: {mentions_weather}"
                )
            else:
                self.log_test(
                    "Verifier Agent - Verification",
                    False,
                    error=f"Invalid verification result: {verification}"
                )
                
        except Exception as e:
            self.log_test("Verifier Agent - Exception Handling", False, error=str(e))
    
    def test_end_to_end_workflows(self):
        """Test complete end-to-end workflows"""
        print("\n🔄 Testing End-to-End Workflows...")
        
        # Test weather workflow
        try:
            weather_result = self.assistant.process_task("What is the weather in Paris?")
            
            if isinstance(weather_result, dict):
                status = weather_result.get("status")
                final_answer = weather_result.get("final_answer")
                stages = weather_result.get("stages", {})
                
                # Check all stages completed
                planning_success = stages.get("planning", {}).get("status") == "success"
                execution_success = stages.get("execution", {}).get("status") == "success"
                verification_success = stages.get("verification", {}).get("status") == "success"
                
                self.log_test(
                    "E2E - Weather Workflow",
                    status == "complete" and final_answer,
                    f"Status: {status}, Planning: {planning_success}, Execution: {execution_success}, Verification: {verification_success}"
                )
                
                # Check if answer mentions Paris and weather
                if final_answer:
                    mentions_paris = "paris" in final_answer.lower()
                    mentions_weather = any(word in final_answer.lower() 
                                         for word in ["weather", "temperature", "rain", "sunny", "cloudy"])
                    
                    self.log_test(
                        "E2E - Weather Answer Quality",
                        mentions_paris and mentions_weather,
                        f"Mentions Paris: {mentions_paris}, Mentions weather: {mentions_weather}"
                    )
            else:
                self.log_test(
                    "E2E - Weather Workflow",
                    False,
                    error=f"Invalid workflow result: {weather_result}"
                )
                
        except Exception as e:
            self.log_test("E2E - Weather Workflow Exception", False, error=str(e))
        
        # Test news workflow
        try:
            news_result = self.assistant.process_task("Get me the latest technology news")
            
            if isinstance(news_result, dict):
                status = news_result.get("status")
                final_answer = news_result.get("final_answer")
                
                self.log_test(
                    "E2E - News Workflow",
                    status in ["complete", "partial"] and final_answer,
                    f"Status: {status}, Has answer: {bool(final_answer)}"
                )
                
                # Check if answer mentions technology or news
                if final_answer:
                    mentions_tech = any(word in final_answer.lower() 
                                      for word in ["technology", "tech", "news", "article"])
                    
                    self.log_test(
                        "E2E - News Answer Quality",
                        mentions_tech,
                        f"Mentions tech/news: {mentions_tech}"
                    )
            else:
                self.log_test(
                    "E2E - News Workflow",
                    False,
                    error=f"Invalid news workflow result: {news_result}"
                )
                
        except Exception as e:
            self.log_test("E2E - News Workflow Exception", False, error=str(e))
    
    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting AI Operations Assistant Backend Tests\n")
        print("=" * 60)
        
        # Test individual components
        self.test_weather_tool()
        self.test_news_tool()
        self.test_gemini_client()
        self.test_planner_agent()
        self.test_executor_agent()
        self.test_verifier_agent()
        
        # Test end-to-end workflows
        self.test_end_to_end_workflows()
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        # Show failed tests
        failed_tests = [test for test in self.test_results if not test["success"]]
        if failed_tests:
            print(f"\n❌ Failed Tests ({len(failed_tests)}):")
            for test in failed_tests:
                print(f"  - {test['test_name']}: {test['error']}")
        
        return {
            "total_tests": self.tests_run,
            "passed_tests": self.tests_passed,
            "success_rate": (self.tests_passed/self.tests_run)*100 if self.tests_run > 0 else 0,
            "failed_tests": failed_tests,
            "all_results": self.test_results
        }


def main():
    """Main test execution"""
    tester = AIOperationsBackendTester()
    results = tester.run_all_tests()
    
    # Save results to file
    with open("/app/backend_test_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Results saved to /app/backend_test_results.json")
    
    # Return exit code based on success rate
    return 0 if results["success_rate"] >= 80 else 1


if __name__ == "__main__":
    sys.exit(main())