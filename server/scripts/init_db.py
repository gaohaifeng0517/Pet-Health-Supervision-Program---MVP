import psycopg2
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import settings

SQL_SCHEMA = """
-- 启用UUID扩展 (PostgreSQL 13+自带gen_random_uuid, 13以下需要pgcrypto)
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 创建枚举类型
DO $$ BEGIN
    CREATE TYPE membership_type AS ENUM ('free', 'monthly', 'yearly', 'lifetime');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE pet_species AS ENUM ('dog', 'cat', 'other');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE pet_gender AS ENUM ('male', 'female', 'unknown');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE task_type AS ENUM ('checkin', 'training', 'medication', 'other');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE task_priority AS ENUM ('high', 'medium', 'low');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE alert_type AS ENUM ('warning', 'danger', 'info');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE alert_source AS ENUM ('system', 'ai', 'manual');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE health_record_type AS ENUM ('vaccine', 'checkup', 'illness', 'surgery');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE plan_type AS ENUM ('diet', 'training', 'recovery', 'medication', 'custom');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE plan_status AS ENUM ('draft', 'active', 'paused', 'completed', 'cancelled');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE conversation_role AS ENUM ('user', 'assistant', 'system');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE service_type AS ENUM ('hospital', 'grooming', 'boarding', 'training');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE coupon_type AS ENUM ('discount', 'cashback', 'gift');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE coupon_status AS ENUM ('unused', 'used', 'expired');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE feedback_type AS ENUM ('bug', 'feature', 'complaint', 'other');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE feedback_status AS ENUM ('pending', 'processing', 'resolved', 'closed');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phone VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    nickname VARCHAR(50),
    avatar_url VARCHAR(500),
    membership_type membership_type DEFAULT 'free',
    membership_expire_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP,
    deleted_at TIMESTAMP
);

-- 宠物表
CREATE TABLE IF NOT EXISTS pets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(50) NOT NULL,
    species pet_species NOT NULL,
    breed VARCHAR(50),
    gender pet_gender,
    birthday DATE,
    weight DECIMAL(5,2),
    avatar_url VARCHAR(500),
    health_score INT DEFAULT 100,
    is_primary BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_pets_user_id ON pets(user_id);
CREATE INDEX IF NOT EXISTS idx_pets_user_primary ON pets(user_id, is_primary);

-- 宠物勋章表
CREATE TABLE IF NOT EXISTS pet_badges (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pet_id UUID NOT NULL REFERENCES pets(id) ON DELETE CASCADE,
    badge_type VARCHAR(50) NOT NULL,
    badge_name VARCHAR(100) NOT NULL,
    earned_at TIMESTAMP DEFAULT NOW()
);

-- 计划表 (需要在tasks表之前创建，因为tasks表引用了plans表)
CREATE TABLE IF NOT EXISTS plans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pet_id UUID NOT NULL REFERENCES pets(id) ON DELETE CASCADE,
    type plan_type NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    goals JSONB,
    notes TEXT,
    custom_prompt TEXT,
    duration_days INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    progress INT DEFAULT 0,
    status plan_status DEFAULT 'active',
    ai_generated BOOLEAN DEFAULT true,
    ai_model_version VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_plans_pet ON plans(pet_id, status);

-- 任务表
CREATE TABLE IF NOT EXISTS tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pet_id UUID NOT NULL REFERENCES pets(id) ON DELETE CASCADE,
    type task_type NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    scheduled_time TIME,
    priority task_priority DEFAULT 'medium',
    is_completed BOOLEAN DEFAULT false,
    completed_at TIMESTAMP,
    is_recurring BOOLEAN DEFAULT false,
    recurrence_rule JSONB,
    plan_id UUID REFERENCES plans(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_tasks_pet_id ON tasks(pet_id);
CREATE INDEX IF NOT EXISTS idx_tasks_pet_date ON tasks(pet_id, created_at);
CREATE INDEX IF NOT EXISTS idx_tasks_plan_id ON tasks(plan_id);

-- 预警表
CREATE TABLE IF NOT EXISTS alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pet_id UUID NOT NULL REFERENCES pets(id) ON DELETE CASCADE,
    type alert_type NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    source alert_source DEFAULT 'system',
    is_read BOOLEAN DEFAULT false,
    action_url VARCHAR(500),
    expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_alerts_pet_unread ON alerts(pet_id, is_read) WHERE is_read = false;

-- 健康记录表
CREATE TABLE IF NOT EXISTS health_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pet_id UUID NOT NULL REFERENCES pets(id) ON DELETE CASCADE,
    type health_record_type NOT NULL,
    title VARCHAR(200) NOT NULL,
    record_date DATE NOT NULL,
    hospital_name VARCHAR(100),
    doctor_name VARCHAR(50),
    diagnosis TEXT,
    treatment TEXT,
    medications JSONB,
    cost DECIMAL(10,2),
    attachments JSONB,
    notes TEXT,
    next_visit_date DATE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_health_records_pet_date ON health_records(pet_id, record_date DESC);

-- 计划任务表
CREATE TABLE IF NOT EXISTS plan_tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    plan_id UUID NOT NULL REFERENCES plans(id) ON DELETE CASCADE,
    day_number INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    is_completed BOOLEAN DEFAULT false,
    completed_at TIMESTAMP,
    sort_order INT DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_plan_tasks_plan ON plan_tasks(plan_id, day_number);

-- AI对话记录表
CREATE TABLE IF NOT EXISTS ai_conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    pet_id UUID REFERENCES pets(id) ON DELETE CASCADE,
    session_id UUID NOT NULL,
    role conversation_role NOT NULL,
    content TEXT NOT NULL,
    tokens_used INT,
    model_name VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_ai_conversations_session ON ai_conversations(session_id, created_at);

-- 文章表
CREATE TABLE IF NOT EXISTS articles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(200) NOT NULL,
    summary TEXT,
    content TEXT NOT NULL,
    cover_image VARCHAR(500),
    category VARCHAR(50) NOT NULL,
    tags JSONB,
    read_time_minutes INT,
    view_count INT DEFAULT 0,
    like_count INT DEFAULT 0,
    target_species JSONB,
    is_published BOOLEAN DEFAULT false,
    published_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_articles_category ON articles(category, is_published);

-- 商品表
CREATE TABLE IF NOT EXISTS products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    original_price DECIMAL(10,2),
    image_url VARCHAR(500),
    category VARCHAR(50) NOT NULL,
    brand VARCHAR(100),
    rating DECIMAL(2,1),
    review_count INT DEFAULT 0,
    affiliate_url VARCHAR(500),
    target_species JSONB,
    target_age_range JSONB,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 趣味测试表
CREATE TABLE IF NOT EXISTS fun_tests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(100) NOT NULL,
    description TEXT,
    icon VARCHAR(50),
    color VARCHAR(20),
    questions JSONB NOT NULL,
    result_rules JSONB NOT NULL,
    is_active BOOLEAN DEFAULT true,
    participation_count INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 测试结果表
CREATE TABLE IF NOT EXISTS fun_test_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    test_id UUID NOT NULL REFERENCES fun_tests(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    pet_id UUID NOT NULL REFERENCES pets(id) ON DELETE CASCADE,
    answers JSONB NOT NULL,
    result_type VARCHAR(50) NOT NULL,
    result_content JSONB NOT NULL,
    shared_count INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 本地服务表
CREATE TABLE IF NOT EXISTS local_services (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    type service_type NOT NULL,
    description TEXT,
    address VARCHAR(300) NOT NULL,
    latitude DECIMAL(10,8),
    longitude DECIMAL(11,8),
    phone VARCHAR(20),
    business_hours JSONB,
    rating DECIMAL(2,1),
    review_count INT DEFAULT 0,
    price_range VARCHAR(20),
    images JSONB,
    services JSONB,
    is_verified BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 会员表
CREATE TABLE IF NOT EXISTS memberships (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type membership_type NOT NULL,
    price_paid DECIMAL(10,2) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    payment_method VARCHAR(50),
    transaction_id VARCHAR(100),
    status VARCHAR(20) DEFAULT 'active',
    auto_renew BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 优惠券表
CREATE TABLE IF NOT EXISTS coupons (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(20) UNIQUE,
    name VARCHAR(100) NOT NULL,
    type coupon_type NOT NULL,
    value DECIMAL(10,2) NOT NULL,
    min_spend DECIMAL(10,2) DEFAULT 0,
    applicable_products JSONB,
    total_quantity INT,
    remaining_quantity INT,
    start_date DATE,
    end_date DATE,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 用户优惠券表
CREATE TABLE IF NOT EXISTS user_coupons (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    coupon_id UUID NOT NULL REFERENCES coupons(id) ON DELETE CASCADE,
    status coupon_status DEFAULT 'unused',
    used_at TIMESTAMP,
    order_id UUID,
    received_at TIMESTAMP DEFAULT NOW()
);

-- 通知设置表
CREATE TABLE IF NOT EXISTS notification_settings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task_reminder BOOLEAN DEFAULT true,
    health_alert BOOLEAN DEFAULT true,
    ai_suggestion BOOLEAN DEFAULT true,
    community BOOLEAN DEFAULT false,
    promotion BOOLEAN DEFAULT false,
    quiet_hours_enabled BOOLEAN DEFAULT false,
    quiet_hours_start TIME,
    quiet_hours_end TIME,
    updated_at TIMESTAMP
);

-- 用户反馈表
CREATE TABLE IF NOT EXISTS feedbacks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type feedback_type NOT NULL,
    content TEXT NOT NULL,
    contact VARCHAR(100),
    attachments JSONB,
    status feedback_status DEFAULT 'pending',
    admin_reply TEXT,
    resolved_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 插入示例文章
INSERT INTO articles (title, summary, category, content, read_time_minutes, is_published, published_at) VALUES
('狗狗夏季防暑指南', '炎炎夏日，如何保护您的爱犬免受高温侵害', '健康护理', '夏季是狗狗中暑的高发季节。请确保狗狗随时有足够的清水，避免在正午时分外出遛狗，可以使用宠物凉垫帮助降温。如果发现狗狗出现喘气急促、流口水过多等症状，请立即采取降温措施并就医。', 5, true, NOW()),
('猫咪挑食怎么办', '解决猫咪挑食问题的实用技巧', '饮食营养', '很多猫咪都有挑食的习惯。建议采用定时定量喂食，避免零食过多。可以尝试更换不同口味的猫粮，或添加少量猫罐头增加适口性。如果持续挑食，建议排除健康问题。', 4, true, NOW()),
('如何训练狗狗定点上厕所', '简单有效的如厕训练方法', '行为训练', '定点上厕所是每只狗狗都需要学会的基本技能。选择固定的排泄区域，在狗狗吃完饭后15-30分钟带它去指定位置。每次成功后给予奖励和表扬。保持耐心，通常需要2-4周时间。', 6, true, NOW()),
('新手养猫必备清单', '迎接小猫咪需要准备什么', '新手指南', '迎接新猫咪需要准备：猫粮和食盆、饮水器、猫砂盆和猫砂、猫抓板、猫窝、指甲剪、梳子。建议先带猫咪做健康检查，并逐步让它适应新环境。', 5, true, NOW()),
('宠物疫苗接种指南', '了解疫苗种类和接种时间', '健康护理', '狗狗需要接种的核心疫苗包括：犬瘟热、细小病毒、狂犬病疫苗。猫咪需要接种：猫三联疫苗、狂犬病疫苗。首次接种后需要定期加强免疫，请遵医嘱进行。', 7, true, NOW())
ON CONFLICT DO NOTHING;

-- 插入示例趣味测试
INSERT INTO fun_tests (title, description, icon, color, questions, result_rules) VALUES
('测测你家宠物的性格', '通过几个简单问题了解你家宠物的性格特点', '🐾', '#FF6B6B', 
'[
  {"id": 1, "question": "你的宠物见到陌生人时会？", "options": ["主动上前打招呼", "保持距离观察", "躲起来", "大声叫唤"]},
  {"id": 2, "question": "玩耍时，你的宠物更喜欢？", "options": ["激烈的追逐游戏", "安静的益智玩具", "独自玩耍", "和主人互动"]},
  {"id": 3, "question": "面对新环境，你的宠物会？", "options": ["兴奋地探索", "谨慎地观察", "紧张不安", "完全不在意"]}
]',
'[
  {"type": "外向型", "description": "你的宠物性格开朗，喜欢社交，适应能力强", "traits": ["友善", "活泼", "好奇"]},
  {"type": "内向型", "description": "你的宠物比较安静，喜欢独处，需要更多耐心", "traits": ["安静", "独立", "敏感"]},
  {"type": "平衡型", "description": "你的宠物性格均衡，既能社交也能独处", "traits": ["稳定", "适应性强", "温和"]}
]')
ON CONFLICT DO NOTHING;
"""

def init_database():
    try:
        conn = psycopg2.connect(settings.DATABASE_URL)
        cur = conn.cursor()
        
        cur.execute(SQL_SCHEMA)
        conn.commit()
        
        cur.close()
        conn.close()
        
        print("数据库初始化完成!")
        
    except Exception as e:
        print(f"数据库初始化失败: {str(e)}")
        raise

if __name__ == "__main__":
    init_database()
