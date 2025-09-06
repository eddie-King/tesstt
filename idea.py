import os
from typing import List

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

os.environ["GOOGLE_API_KEY"] = "AIzaSyAhq5l7pg5_tk451iZ1ajzEoLEWKZu1D4A"
class BlogIdeas(BaseModel):
    """Lớp chứa danh sách các ý tưởng bài viết blog"""
    ideas: List[str] = Field(description="Một danh sách gồm 5 ý tưởng tiêu đề bài viết blog.")



parser = PydanticOutputParser(pydantic_object=BlogIdeas)

template_string = """
Bạn là một chuyên gia sáng tạo nội dung và viết blog.
Nhiệm vụ của bạn là tạo ra 5 ý tưởng tiêu đề bài viết hấp dẫn dựa trên chủ đề được đưa ra.
Hãy đảm bảo các ý tưởng đa dạng, độc đáo và thu hút người đọc.
{format_instructions}

Chủ đề: {topic}
"""
prompt = ChatPromptTemplate.from_template(
    template = template_string,
    partial_variables = {"format_instructions": parser.get_format_instructions()},
)

model = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.7
    )

chain = prompt | model | parser

input_topic = "hanu"

response = chain.invoke({"topic": input_topic})

# In kết quả
print(f"Chủ đề: '{input_topic}'")
print("-" * 30)
print(f"Kiểu dữ liệu trả về: {type(response)}")
print(f"Danh sách các ý tưởng (dạng đối tượng): {response}")

list_of_ideas = response.ideas
print("\nĐây là danh sách các ý tưởng của bạn (list Python):")
for i, idea in enumerate(list_of_ideas, 1):
    print(f"{i}. {idea}")