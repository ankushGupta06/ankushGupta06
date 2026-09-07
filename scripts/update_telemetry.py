import os
import requests

def get_github_stats():
    token = os.getenv("GH_TOKEN")
    if not token:
        return 0
    
    headers = {"Authorization": f"Bearer {token}"}
    query = """
    {
      user(login: "ankushGupta06") {
        contributionsCollection {
          contributionCalendar { totalContributions }
        }
      }
    }
    """
    try:
        response = requests.post("https://api.github.com/graphql", json={'query': query}, headers=headers).json()
        return response['data']['user']['contributionsCollection']['contributionCalendar']['totalContributions']
    except Exception:
        return 0

def get_leetcode_stats():
    query = """
    { 
      matchedUser(username: "ankushgupta06") { 
        submitStats: submitStatsGlobal { 
          acSubmissionNum { count } 
        } 
      } 
    }
    """
    try:
        response = requests.post("https://leetcode.com/graphql", json={"query": query}).json()
        return response['data']['matchedUser']['submitStats'][0]['count']
    except Exception:
        return 400 # Fallback default

def generate_bar(value, max_value=2000, length=20):
    fill_count = min(int((value / max_value) * length), length) 
    return ("▓" * fill_count) + ("░" * (length - fill_count))

def main():
    # 1. Fetch Data
    total_commits = get_github_stats()
    lc_solved = get_leetcode_stats()
    
    # 2. Generate Visuals
    contrib_bar = generate_bar(total_commits, max_value=2000)
    lc_bar = generate_bar(lc_solved, max_value=1000)
    
    # 3. Read Template
    template_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'telemetry_template.svg')
    with open(template_path, "r") as file:
        svg_data = file.read()

    # 4. Inject Data
    svg_data = svg_data.replace("{COMMIT_COUNT}", f"{total_commits:04d}")
    svg_data = svg_data.replace("{CONTRIB_BAR}", contrib_bar)
    svg_data = svg_data.replace("{LC_SOLVED}", f"{lc_solved:04d}")
    svg_data = svg_data.replace("{LC_BAR}", lc_bar)

    # 5. Write Output to root directory
    output_path = os.path.join(os.path.dirname(__file__), '..', 'telemetry.svg')
    with open(output_path, "w") as file:
        file.write(svg_data)
        
    print("Telemetry generated successfully.")

if __name__ == "__main__":
    main()
