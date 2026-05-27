import argparse
import time
from prometheus_client import start_http_server, Gauge
import requests

# 定义指标
jenkins_job_count = Gauge('jenkins_job_count', 'Total number of Jenkins jobs')
jenkins_build_success = Gauge('jenkins_build_success', 'Jenkins build success count', ['job_name'])
jenkins_build_failure = Gauge('jenkins_build_failure', 'Jenkins build failure count', ['job_name'])
jenkins_build_duration = Gauge('jenkins_build_duration', 'Jenkins build duration seconds', ['job_name'])

def get_jobs(url, user, password):
    """获取 Jenkins 所有任务（兼容老版本 API）"""
    api_url = f"{url}/api/json?pretty=true"
    try:
        resp = requests.get(api_url, auth=(user, password), timeout=10)
        if resp.status_code == 200:
            return resp.json().get('jobs', [])
    except Exception as e:
        print(f"获取任务列表失败: {e}")
    return []

def collect_metrics(url, user, password):
    jobs = get_jobs(url, user, password)
    jenkins_job_count.set(len(jobs))
    
    for job in jobs:
        job_name = job['name']
        job_url = job['url']
        # 重置指标
        jenkins_build_success.labels(job_name).set(0)
        jenkins_build_failure.labels(job_name).set(0)
        jenkins_build_duration.labels(job_name).set(0)
        
        # 获取最新构建状态
        try:
            builds_url = f"{job_url}api/json?pretty=true"
            builds_resp = requests.get(builds_url, auth=(user, password), timeout=10)
            if builds_resp.status_code == 200:
                builds = builds_resp.json().get('builds', [])
                if builds:
                    latest_build = builds[0]
                    build_url = latest_build['url'] + 'api/json'
                    build_resp = requests.get(build_url, auth=(user, password), timeout=10)
                    if build_resp.status_code == 200:
                        build_data = build_resp.json()
                        result = build_data.get('result')
                        duration = build_data.get('duration', 0) / 1000
                        
                        if result == 'SUCCESS':
                            jenkins_build_success.labels(job_name).set(1)
                        elif result == 'FAILURE':
                            jenkins_build_failure.labels(job_name).set(1)
                        jenkins_build_duration.labels(job_name).set(duration)
        except Exception as e:
            print(f"采集任务 {job_name} 指标失败: {e}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--user", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--port", default=8888, type=int)
    args = parser.parse_args()
    
    start_http_server(args.port)
    print(f"Exporter 已启动，端口: {args.port}")
    
    while True:
        collect_metrics(args.url, args.user, args.password)
        time.sleep(30)

if __name__ == "__main__":
    main()
