#!/usr/bin/env python3
"""简单测试所有新功能"""

import requests
import json

BASE_URL = "http://localhost:3000/api"

def test_features():
    print("=" * 60)
    print("测试所有新功能")
    print("=" * 60)
    print()
    
    # 1. 登录
    print("1. 登录...")
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "phone": "13800138000",
        "password": "123456"
    })
    
    if response.status_code != 200:
        print("❌ 登录失败")
        return
    
    token = response.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ 登录成功")
    print()
    
    # 2. 获取宠物列表
    print("2. 获取宠物列表...")
    response = requests.get(f"{BASE_URL}/pets", headers=headers)
    pets_data = response.json()
    pets = pets_data.get("pets", [])
    
    if not pets:
        print("  没有宠物，创建一个...")
        response = requests.post(f"{BASE_URL}/pets", headers=headers, json={
            "name": "测试宠物",
            "species": "dog",
            "breed": "测试品种",
            "gender": "male"
        })
        if response.status_code == 200:
            pet = response.json().get("pet", {})
            pet_id = pet["id"]
            print(f"  ✅ 创建宠物成功: {pet['name']}")
        else:
            print(f"  ❌ 创建宠物失败")
            return
    else:
        pet_id = pets[0]["id"]
        pet_name = pets[0]["name"]
        print(f"✅ 找到宠物: {pet_name} (ID: {pet_id})")
    
    print()
    
    # 3. 测试宠物编辑功能
    print("3. 测试宠物编辑功能...")
    response = requests.put(f"{BASE_URL}/pets/{pet_id}", headers=headers, json={
        "name": "测试宠物(已更新)",
        "species": "dog",
        "breed": "更新品种",
        "gender": "male"
    })
    
    if response.status_code == 200:
        print("✅ 更新宠物信息成功")
    else:
        print(f"❌ 更新宠物失败: {response.text}")
    
    print()
    
    # 4. 测试任务功能
    print("4. 测试任务功能...")
    
    # 添加任务
    print("  - 添加任务...")
    response = requests.post(f"{BASE_URL}/pets/{pet_id}/tasks", headers=headers, json={
        "type": "checkin",
        "title": "测试任务",
        "scheduled_time": "10:00"
    })
    
    if response.status_code == 200:
        task = response.json().get("task", {})
        task_id = task["id"]
        print(f"  ✅ 添加任务成功: {task['title']} (ID: {task_id})")
        
        # 切换任务状态
        print("  - 切换任务状态...")
        response = requests.post(f"{BASE_URL}/pets/{pet_id}/tasks/{task_id}/toggle", headers=headers)
        if response.status_code == 200:
            print("  ✅ 切换任务状态成功")
        else:
            print(f"  ❌ 切换任务状态失败: {response.text}")
    else:
        print(f"  ❌ 添加任务失败: {response.text}")
    
    # 获取任务列表
    print("  - 获取任务列表...")
    response = requests.get(f"{BASE_URL}/pets/{pet_id}/tasks", headers=headers)
    if response.status_code == 200:
        tasks_data = response.json()
        tasks = tasks_data.get("tasks", [])
        print(f"  ✅ 任务列表: {len(tasks)}个任务")
    else:
        print(f"  ❌ 获取任务列表失败")
    
    print()
    
    # 5. 测试健康记录功能
    print("5. 测试健康记录功能...")
    
    # 添加健康记录
    print("  - 添加健康记录...")
    response = requests.post(f"{BASE_URL}/pets/{pet_id}/health-records", headers=headers, json={
        "type": "vaccine",
        "title": "测试疫苗",
        "record_date": "2024-12-02",
        "hospital_name": "测试医院",
        "doctor_name": "测试医生",
        "notes": "测试记录"
    })
    
    if response.status_code == 200:
        record = response.json().get("record", {})
        record_id = record["id"]
        print(f"  ✅ 添加健康记录成功: {record['title']} (ID: {record_id})")
    else:
        print(f"  ❌ 添加健康记录失败: {response.text}")
    
    # 获取健康记录列表
    print("  - 获取健康记录列表...")
    response = requests.get(f"{BASE_URL}/pets/{pet_id}/health-records", headers=headers)
    if response.status_code == 200:
        health_data = response.json()
        records = health_data.get("records", [])
        print(f"  ✅ 健康记录列表: {len(records)}条记录")
    else:
        print(f"  ❌ 获取健康记录列表失败")
    
    print()
    
    # 6. 测试AI功能
    print("6. 测试AI功能...")
    try:
        response = requests.post(
            f"{BASE_URL}/ai/chat",
            headers=headers,
            json={"pet_id": pet_id, "message": "你好"},
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ AI对话成功")
            print(f"   回复: {result.get('reply', '')[:50]}...")
        else:
            print(f"❌ AI对话失败: {response.text}")
    except Exception as e:
        print(f"❌ AI对话异常: {str(e)}")
    
    print()
    print("=" * 60)
    print("✅ 所有功能测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_features()
