# Project: Food Demand Analysis

## 1. Project Overview
تحليل بيانات طلبات الوجبات لشركة توصيل وجبات جاهزة تعمل عبر شبكة من مراكز التجهيز (Fulfilment Centers)؛ بهدف تقليل الهدر ونفاد المخزون، وقياس أثر العروض الترويجية والخصومات على الطلب، وتقديم توصيات عملية لعميل غير تقني.

## 2. Data Description (`data/raw/` — Read-Only)
- `train.csv`: الطلبات الأسبوعية لكل وجبة في كل مركز (145 أسبوعاً).
  - الأعمدة: `id`, `week`, `center_id`, `meal_id`, `checkout_price`, `base_price`, `emailer_for_promotion`, `homepage_featured`, `num_orders`
- `fulfilment_center_info.csv`: بيانات المراكز (`center_id`, `city_code`, `region_code`, `center_type`, `op_area`).
- `meal_info.csv`: بيانات الوجبات (`meal_id`, `category`, `cuisine`).

## 3. Repository Structure
- `data/raw/`: البيانات الخام (ممنوع التعديل عليها أو رفعها إلى GitHub).
- `notebooks/`: دفاتر التحليل والتنظيف (`*.ipynb`).
- `docs/`: التوثيق مثل `cleaning_decisions.md`.
- `reports/figures/`: الرسوم البيانية بصيغة PNG.

## 4. Working Rules
1. لا يُسمح بتعديل أي ملف داخل `data/raw/` تحت أي ظرف.
2. بعد كل عملية ربط (`merge`) أو تصفية أو حذف، يجب طباعة عدد الصفوف ومجموع `num_orders`.
3. لا يُذكر أي رقم في التقرير النهائي إلا إذا كان ناتجاً موثقاً في دفتر التحليل.
4. يُمنع استخدام كلمة «يسبب» أو ادعاء السببية دون دليل؛ يُستخدم وصف الارتباط أو الفرق الملاحظ فقط.
5. يجب أن يتضمن كل تقرير قسم «حدود التحليل».
