-- 为 b_user 表添加 token 过期时间字段
-- 执行前请确保已连接到正确的数据库

USE book;

-- 添加 token_expire_time 字段（如果不存在）
ALTER TABLE b_user 
ADD COLUMN token_expire_time DATETIME NULL COMMENT 'token过期时间';

-- 添加 admin_token_expire_time 字段（如果不存在）
ALTER TABLE b_user 
ADD COLUMN admin_token_expire_time DATETIME NULL COMMENT 'admin_token过期时间';

-- 如果字段已存在，上面的语句会报错，可以忽略
-- 或者先检查字段是否存在：
-- SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS 
-- WHERE TABLE_SCHEMA = 'book' AND TABLE_NAME = 'b_user' AND COLUMN_NAME = 'token_expire_time';

