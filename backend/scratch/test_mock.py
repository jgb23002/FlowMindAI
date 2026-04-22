import json
from typing import Any

class MockLLMClient:
    def invoke(self, input_data: Any, config: Any = None, **kwargs: Any) -> Any:
        class MockResponse:
            content = json.dumps({"title": "Mock"})
        return MockResponse()

    def __or__(self, other):
        return self

# Minimal mock of a prompt template
class MockPrompt:
    def __or__(self, other):
        # In LangChain, prompt | client returns a sequence
        # We'll just return something that has an invoke method
        class Sequence:
            def __init__(self, p, c):
                self.p = p
                self.c = c
            def invoke(self, data):
                return self.c.invoke(data)
        return Sequence(self, other)

prompt = MockPrompt()
client = MockLLMClient()
chain = prompt | client
result = chain.invoke({"description": "test"})
print(f"Result: {result.content}")
