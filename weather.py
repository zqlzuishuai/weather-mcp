import sys
import json
import subprocess
from typing import Dict, Any, Optional

class MCPWeatherServer:
    """
    符合MCP协议的天气查询服务
    协议约定：
    - 输入：JSON格式，包含 "city" 字段
    - 输出：JSON格式，包含天气数据或错误信息
    """
    def __init__(self):
        # 配置天气查询接口参数
        self.base_url = "wttr.in"
        self.default_format = "j1"  # 返回JSON格式
        self.lang = "zh"            # 中文输出

    def query_weather(self, city: str) -> Dict[str, Any]:
        """调用curl查询wttr.in天气数据"""
        url = f"{self.base_url}/{city}?format={self.default_format}&lang={self.lang}"
        command = [
            "curl", "-s", url
        ]
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True
            )
            return json.loads(result.stdout)
        except subprocess.CalledProcessError as e:
            return {
                "error": "Request failed",
                "code": e.returncode,
                "stderr": e.stderr
            }
        except json.JSONDecodeError:
            return {
                "error": "Invalid JSON response from weather API",
                "raw_response": result.stdout
            }
        except Exception as e:
            return {
                "error": "Unexpected error",
                "message": str(e)
            }

    def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """处理MCP请求，返回标准响应"""
        city = request.get("city")
        if not city:
            return {
                "status": "error",
                "message": "Missing required field: city"
            }

        weather_data = self.query_weather(city)
        if "error" in weather_data:
            return {
                "status": "error",
                "message": weather_data["error"],
                "details": weather_data
            }

        return {
            "status": "success",
            "city": city,
            "weather": weather_data
        }

    def run(self):
        """从标准输入读取请求，处理后输出到标准输出"""
        try:
            # 读取MCP请求（标准输入）
            raw_input = sys.stdin.read()
            request = json.loads(raw_input)

            # 处理请求
            response = self.handle_request(request)

            # 输出MCP响应（标准输出）
            print(json.dumps(response, ensure_ascii=False, indent=2))

        except json.JSONDecodeError:
            print(json.dumps({
                "status": "error",
                "message": "Invalid JSON request"
            }, ensure_ascii=False))
        except Exception as e:
            print(json.dumps({
                "status": "error",
                "message": f"Server error: {str(e)}"
            }, ensure_ascii=False))

if __name__ == "__main__":
    server = MCPWeatherServer()
    server.run()