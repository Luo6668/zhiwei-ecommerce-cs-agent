USE ecommerce;

-- 体验演示数据：短订单号 + 更丰富商品库。
-- 目标：让演示时可以直接问“查订单1001”“1002能取消吗”“查P006库存”。

DELETE FROM logistics_trace WHERE order_id IN ('1001','1002','1003','1004','1005','1006','1007','1008','1009','1010','1011','1012');
DELETE FROM logistics WHERE order_id IN ('1001','1002','1003','1004','1005','1006','1007','1008','1009','1010','1011','1012');
DELETE FROM refunds WHERE order_id IN ('1001','1002','1003','1004','1005','1006','1007','1008','1009','1010','1011','1012');
DELETE FROM order_items WHERE order_id IN ('1001','1002','1003','1004','1005','1006','1007','1008','1009','1010','1011','1012');
DELETE FROM orders WHERE order_id IN ('1001','1002','1003','1004','1005','1006','1007','1008','1009','1010','1011','1012');

INSERT INTO users (user_id, username, phone, email, level, created_at) VALUES
('U003', '王同学', '13800138003', 'wang@example.com', 1, NOW()),
('U004', '陈女士', '13800138004', 'chen@example.com', 4, NOW()),
('U005', 'DemoUser', '13800138005', 'demo@example.com', 2, NOW())
ON DUPLICATE KEY UPDATE
username = VALUES(username),
phone = VALUES(phone),
email = VALUES(email),
level = VALUES(level);

INSERT INTO products (product_id, name, category, brand, price, original_price, description, image_url, sales, rating, created_at) VALUES
('P006', 'Lenovo 小新 Pro 14 2024', '电脑', 'Lenovo', 5299.00, 5799.00, '14英寸2.8K屏幕, 锐龙7处理器, 适合学生办公和轻度剪辑', '', 8300, 4.7, NOW()),
('P007', 'Dell 灵越 14 Plus', '电脑', 'Dell', 4599.00, 4999.00, '14英寸便携轻薄本, 16GB内存, 适合网课、办公和出差', '', 6200, 4.6, NOW()),
('P008', 'Logitech MX Master 3S 鼠标', '外设', 'Logitech', 599.00, 699.00, '静音点击, 多设备切换, 适合办公和设计', '', 21000, 4.8, NOW()),
('P009', 'Sony WH-1000XM5 头戴耳机', '耳机', 'Sony', 2299.00, 2599.00, '主动降噪, 长续航, 适合通勤和学习', '', 11800, 4.8, NOW()),
('P010', 'DJI Mini 4 Pro 畅飞套装', '无人机', 'DJI', 6988.00, 7588.00, '轻量航拍无人机, 全向避障, 适合旅行拍摄', '', 4600, 4.9, NOW()),
('P011', 'Anker 100W 氮化镓充电器', '充电器', 'Anker', 199.00, 249.00, '三口快充, 支持笔记本和手机同时充电', '', 35000, 4.7, NOW()),
('P012', 'ASUS ROG 幻14 游戏本', '电脑', 'ASUS', 11999.00, 12999.00, '14英寸高性能游戏本, RTX显卡, 适合游戏和创作', '', 3100, 4.8, NOW())
ON DUPLICATE KEY UPDATE
name = VALUES(name),
category = VALUES(category),
brand = VALUES(brand),
price = VALUES(price),
original_price = VALUES(original_price),
description = VALUES(description),
sales = VALUES(sales),
rating = VALUES(rating);

INSERT INTO product_skus (sku_id, product_id, spec_info, price, stock) VALUES
('SKU006', 'P006', '银色 16GB+1TB', 5299.00, 120),
('SKU007', 'P007', '灰色 16GB+512GB', 4599.00, 80),
('SKU008', 'P008', '石墨黑', 599.00, 260),
('SKU009', 'P009', '黑色', 2299.00, 95),
('SKU010', 'P010', '畅飞套装', 6988.00, 45),
('SKU011', 'P011', '白色 100W', 199.00, 500),
('SKU012', 'P012', '白色 32GB+1TB', 11999.00, 25)
ON DUPLICATE KEY UPDATE
product_id = VALUES(product_id),
spec_info = VALUES(spec_info),
price = VALUES(price),
stock = VALUES(stock);

INSERT INTO product_specs (product_id, spec_name, spec_value) VALUES
('P006', '适合人群', '学生、办公、轻度剪辑'),
('P006', '屏幕', '14英寸 2.8K'),
('P007', '适合人群', '办公、网课、出差'),
('P008', '连接方式', '蓝牙/接收器'),
('P009', '续航', '约30小时'),
('P010', '避障', '全向避障'),
('P011', '功率', '100W'),
('P012', '显卡', 'RTX 系列独立显卡');

INSERT INTO orders (order_id, user_id, status, total_amount, pay_amount, freight, address, remark, created_at, updated_at) VALUES
('1001', 'U005', 'shipped', 16999.00, 16999.00, 0, '深圳市南山区科技园', '演示订单：已发货电脑', '2026-01-11 10:20:00', NOW()),
('1002', 'U005', 'pending', 5999.00, 5999.00, 0, '深圳市南山区科技园', '演示订单：待发货，可取消', '2026-01-12 15:35:00', NOW()),
('1003', 'U003', 'delivered', 4999.00, 4999.00, 0, '广州市天河区体育西路', '演示订单：已签收手机', '2026-01-13 09:10:00', NOW()),
('1004', 'U004', 'shipped', 5498.00, 5498.00, 0, '深圳市龙岗区坂田街道', '演示订单：电脑+充电器', '2026-01-14 18:25:00', NOW()),
('1005', 'U003', 'pending', 4599.00, 4599.00, 0, '东莞市松山湖园区', '演示订单：待发货笔记本', '2026-01-15 11:00:00', NOW()),
('1006', 'U004', 'delivered', 6988.00, 6988.00, 0, '深圳市福田区车公庙', '演示订单：已签收无人机', '2026-01-16 16:40:00', NOW()),
('1007', 'U005', 'cancelled', 2299.00, 2299.00, 0, '深圳市南山区科技园', '演示订单：已取消耳机', '2026-01-17 13:15:00', NOW()),
('1008', 'U004', 'after_sales', 11999.00, 11999.00, 0, '深圳市宝安区西乡街道', '演示订单：售后处理中', '2026-01-18 20:05:00', NOW()),
('1009', 'U003', 'refunded', 8999.00, 8999.00, 0, '广州市海珠区客村', '演示订单：已退款手机', '2026-01-19 08:50:00', NOW()),
('1010', 'U005', 'shipped', 6999.00, 6999.00, 0, '深圳市南山区科技园', '演示订单：华为手机已发货', '2026-01-20 10:00:00', NOW()),
('1011', 'U003', 'pending', 599.00, 599.00, 6, '广州市天河区体育西路', '演示订单：鼠标待发货', '2026-01-21 12:30:00', NOW()),
('1012', 'U004', 'delivered', 8999.00, 8999.00, 0, '深圳市龙岗区坂田街道', '演示订单：已签收iPhone', '2026-01-22 14:45:00', NOW());

INSERT INTO order_items (order_id, product_id, sku_id, quantity, price) VALUES
('1001', 'P005', 'SKU005', 1, 16999.00),
('1002', 'P002', 'SKU003', 1, 5999.00),
('1003', 'P003', 'SKU004', 1, 4999.00),
('1004', 'P006', 'SKU006', 1, 5299.00),
('1004', 'P011', 'SKU011', 1, 199.00),
('1005', 'P007', 'SKU007', 1, 4599.00),
('1006', 'P010', 'SKU010', 1, 6988.00),
('1007', 'P009', 'SKU009', 1, 2299.00),
('1008', 'P012', 'SKU012', 1, 11999.00),
('1009', 'P001', 'SKU001', 1, 8999.00),
('1010', 'P004', NULL, 1, 6999.00),
('1011', 'P008', 'SKU008', 1, 599.00),
('1012', 'P001', 'SKU002', 1, 8999.00);

INSERT INTO logistics (order_id, carrier, tracking_no, status, updated_at) VALUES
('1001', '顺丰速运', 'SF1001001', 'in_transit', NOW()),
('1003', '京东物流', 'JD1001003', 'delivered', NOW()),
('1004', '圆通速递', 'YT1001004', 'in_transit', NOW()),
('1006', '顺丰速运', 'SF1001006', 'delivered', NOW()),
('1008', '京东物流', 'JD1001008', 'delivered', NOW()),
('1010', '顺丰速运', 'SF1010010', 'in_transit', NOW()),
('1012', '京东物流', 'JD1012012', 'delivered', NOW());

INSERT INTO logistics_trace (order_id, tracking_no, trace_time, content) VALUES
('1001', 'SF1001001', '2026-01-11 13:00:00', '商家已发货，顺丰已揽收'),
('1001', 'SF1001001', '2026-01-12 08:20:00', '包裹到达深圳转运中心'),
('1001', 'SF1001001', '2026-01-12 15:30:00', '包裹正在派送中'),
('1003', 'JD1001003', '2026-01-14 11:05:00', '包裹已送达，签收人：本人'),
('1004', 'YT1001004', '2026-01-15 10:10:00', '包裹已揽收'),
('1004', 'YT1001004', '2026-01-15 22:30:00', '包裹离开广州分拨中心'),
('1004', 'YT1001004', '2026-01-16 09:45:00', '包裹到达深圳分拨中心'),
('1006', 'SF1001006', '2026-01-17 18:20:00', '包裹已送达，签收人：前台'),
('1008', 'JD1001008', '2026-01-19 19:50:00', '包裹已送达，用户申请售后检测'),
('1010', 'SF1010010', '2026-01-20 18:00:00', '包裹已发出，预计明日送达'),
('1012', 'JD1012012', '2026-01-23 12:10:00', '包裹已送达，签收人：本人');

INSERT INTO refunds (refund_id, order_id, user_id, amount, reason, refund_type, status, created_at) VALUES
('RF1008', '1008', 'U004', 11999.00, '电脑出现质量问题，申请检测售后', '售后退款', 'processing', '2026-01-20 09:00:00'),
('RF1009', '1009', 'U003', 8999.00, '用户取消订单后退款完成', '取消退款', 'success', '2026-01-20 10:30:00');
