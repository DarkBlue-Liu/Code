<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>智慧教室课表查询</title>
    <style>
        :root {
            --primary: #4F46E5;
            --primary-light: #EEF2FF;
            --success: #10B981;
            --busy: #EF4444;
            --bg: #F3F4F6;
            --card-bg: #FFFFFF;
            --text-main: #1F2937;
            --text-sub: #6B7280;
            --shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            --radius: 12px;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; background-color: var(--bg); color: var(--text-main); height: 100vh; display: flex; flex-direction: column; }

        /* Header */
        header {
            background: var(--card-bg);
            padding: 15px 20px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
            position: sticky;
            top: 0;
            z-index: 50;
        }
        .header-title { font-size: 1.1rem; font-weight: 600; }
        .back-btn { 
            border: none; background: none; font-size: 1.2rem; color: var(--primary); cursor: pointer; padding: 5px; 
            visibility: hidden;
        }
        .back-btn.visible { visibility: visible; }

        /* Main Container */
        main { flex: 1; overflow-y: auto; padding: 20px; max-width: 800px; margin: 0 auto; width: 100%; }
        
        /* Views */
        .view { display: none; animation: fadeIn 0.3s ease-out; }
        .view.active { display: block; }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

        /* Home: Campus Grid */
        .campus-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 15px; }
        .campus-card {
            background: var(--card-bg);
            border-radius: var(--radius);
            padding: 25px 15px;
            text-align: center;
            box-shadow: var(--shadow);
            cursor: pointer;
            transition: transform 0.2s;
        }
        .campus-card:active { transform: scale(0.98); }
        .campus-icon { font-size: 2.5rem; margin-bottom: 10px; display: block; }
        .campus-name { font-weight: 600; font-size: 1.1rem; margin-bottom: 5px; }
        .campus-count { font-size: 0.8rem; color: var(--text-sub); }

        /* List: Filters & Cards */
        .filter-container {
            display: flex; gap: 10px; overflow-x: auto; padding-bottom: 10px; margin-bottom: 15px;
            scrollbar-width: none;
        }
        .filter-container::-webkit-scrollbar { display: none; }
        .filter-chip {
            background: var(--card-bg); border: 1px solid #E5E7EB;
            padding: 6px 14px; border-radius: 20px; font-size: 0.85rem;
            white-space: nowrap; cursor: pointer; color: var(--text-sub);
        }
        .filter-chip.active { background: var(--primary); color: white; border-color: var(--primary); }

        .room-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 15px; }
        .room-card {
            background: var(--card-bg); border-radius: var(--radius); padding: 15px;
            box-shadow: var(--shadow); cursor: pointer; position: relative;
            display: flex; flex-direction: column; justify-content: space-between;
            height: 110px;
        }
        .room-top { display: flex; justify-content: space-between; align-items: flex-start; }
        .room-name { font-weight: 700; font-size: 1.1rem; color: var(--text-main); word-break: break-all; line-height: 1.2;}
        .status-badge {
            font-size: 0.7rem; padding: 2px 8px; border-radius: 10px; font-weight: 600;
            white-space: nowrap; margin-left: 5px;
        }
        .status-free { background: #D1FAE5; color: #065F46; }
        .status-busy { background: #FEE2E2; color: #991B1B; }
        
        .room-meta { margin-top: auto; }
        .room-type { font-size: 0.75rem; color: var(--primary); background: var(--primary-light); padding: 2px 6px; border-radius: 4px; display: inline-block; margin-bottom: 4px; }
        .room-cap { font-size: 0.8rem; color: var(--text-sub); }

        /* Detail: Timeline */
        .detail-header { background: var(--card-bg); padding: 20px; border-radius: var(--radius); margin-bottom: 20px; box-shadow: var(--shadow); }
        .detail-title { font-size: 1.5rem; font-weight: 700; margin-bottom: 8px; }
        .detail-tags { display: flex; gap: 8px; flex-wrap: wrap; }
        .tag { font-size: 0.8rem; padding: 4px 8px; border-radius: 6px; background: #F3F4F6; color: var(--text-sub); }

        .timeline { position: relative; padding-left: 10px; }
        .timeline::before {
            content: ''; position: absolute; left: 15px; top: 10px; bottom: 20px;
            width: 2px; background: #E5E7EB;
        }
        .time-block {
            position: relative; padding-left: 35px; margin-bottom: 20px;
        }
        .time-dot {
            position: absolute; left: 6px; top: 5px; width: 20px; height: 20px;
            border-radius: 50%; background: var(--card-bg); border: 4px solid #E5E7EB;
            z-index: 2;
        }
        .time-block.active .time-dot { border-color: var(--primary); background: var(--primary); }
        .time-block.active .time-card { border-left: 4px solid var(--primary); background: #FAFAFA; }
        
        .time-card {
            background: var(--card-bg); padding: 15px; border-radius: 8px;
            box-shadow: 0 1px 2px rgba(0,0,0,0.05); border: 1px solid #F3F4F6;
        }
        .time-range { font-size: 0.85rem; font-weight: 600; color: var(--text-sub); margin-bottom: 4px; }
        .course-name { font-size: 1rem; font-weight: 600; color: var(--text-main); margin-bottom: 4px; }
        .course-info { font-size: 0.85rem; color: var(--text-sub); }
        .empty-slot { color: #9CA3AF; font-style: italic; font-size: 0.9rem; }

        .empty-tip { text-align: center; color: var(--text-sub); padding: 40px 0; font-size: 0.9rem; }
    </style>
</head>
<body>

<header>
    <button class="back-btn" id="backBtn" onclick="goBack()">←</button>
    <div class="header-title" id="pageTitle">选择校区</div>
    <div style="width: 24px;"></div>
</header>

<main>
    <!-- 1. 首页 -->
    <div id="homeView" class="view active">
        <div class="campus-grid" id="campusGrid"></div>
    </div>

    <!-- 2. 列表页 -->
    <div id="listView" class="view">
        <div class="filter-container" id="filterContainer">
            <div class="filter-chip active" onclick="applyFilter('all')">全部</div>
            <div class="filter-chip" onclick="applyFilter('free')">🟢 当前空闲</div>
            <div class="filter-chip" onclick="applyFilter('multimedia')">📺 多媒体</div>
            <div class="filter-chip" onclick="applyFilter('lab')">🧪 实验室</div>
            <div class="filter-chip" onclick="applyFilter('large')">🏢 >100人</div>
        </div>
        <div class="room-list" id="roomList"></div>
        <div id="listEmptyTip" class="empty-tip" style="display:none">暂无符合条件的教室</div>
    </div>

    <!-- 3. 详情页 -->
    <div id="detailView" class="view">
        <div class="detail-header">
            <div class="detail-title" id="detailRoomName">--</div>
            <div class="detail-tags" id="detailTags"></div>
        </div>
        <div class="timeline" id="timelineContainer"></div>
    </div>
</main>

<script>
    // --- 1. 全量数据 (224条) ---
    const rawClassroomData = [
        // 成都校区
        { campus: '成都', name: '4-A107', capacity: 158, type: '多媒体' },
        { campus: '成都', name: '4-A203', capacity: 196, type: '多媒体' },
        { campus: '成都', name: '4-A406', capacity: 266, type: '多媒体' },
        { campus: '成都', name: '4-B105', capacity: 116, type: '多媒体' },
        { campus: '成都', name: '4-B106', capacity: 149, type: '多媒体' },
        { campus: '成都', name: '4-B107', capacity: 116, type: '多媒体' },
        { campus: '成都', name: '4-B108', capacity: 147, type: '多媒体' },
        { campus: '成都', name: '4-B203', capacity: 136, type: '多媒体' },
        { campus: '成都', name: '4-B205', capacity: 116, type: '多媒体' },
        { campus: '成都', name: '4-B206', capacity: 148, type: '多媒体' },
        { campus: '成都', name: '4-B207', capacity: 116, type: '多媒体' },
        { campus: '成都', name: '4-B209', capacity: 116, type: '多媒体' },
        { campus: '成都', name: '4-B302', capacity: 145, type: '多媒体' },
        { campus: '成都', name: '4-B305', capacity: 118, type: '多媒体' },
        { campus: '成都', name: '4-B307', capacity: 118, type: '多媒体' },
        { campus: '成都', name: '4-B308', capacity: 149, type: '多媒体' },
        { campus: '成都', name: '4-B309', capacity: 118, type: '多媒体' },
        { campus: '成都', name: '4-B402', capacity: 143, type: '多媒体' },
        { campus: '成都', name: '4-B404', capacity: 149, type: '多媒体' },
        { campus: '成都', name: '4-B405', capacity: 114, type: '多媒体' },
        { campus: '成都', name: '4-B406', capacity: 135, type: '多媒体' },
        { campus: '成都', name: '4-B407', capacity: 116, type: '多媒体' },
        { campus: '成都', name: '4-B408', capacity: 147, type: '多媒体' },
        { campus: '成都', name: '4-B409', capacity: 116, type: '多媒体' },
        { campus: '成都', name: '4-B502', capacity: 143, type: '多媒体' },
        { campus: '成都', name: '4-B505', capacity: 70, type: '多媒体' },
        { campus: '成都', name: '4-B507', capacity: 70, type: '多媒体' },
        { campus: '成都', name: '4-B509', capacity: 67, type: '多媒体' },
        { campus: '成都', name: '4-B510', capacity: 68, type: '多媒体' },
        { campus: '成都', name: '4-B602', capacity: 141, type: '多媒体' },
        { campus: '成都', name: '4-B605', capacity: 54, type: '多媒体' },
        { campus: '成都', name: '4-B608', capacity: 148, type: '多媒体' },
        { campus: '成都', name: '4-B609', capacity: 67, type: '多媒体' },
        { campus: '成都', name: '4-C103', capacity: 130, type: '多媒体' },
        { campus: '成都', name: '4-C105', capacity: 130, type: '多媒体' },
        { campus: '成都', name: '4-C106', capacity: 148, type: '多媒体' },
        { campus: '成都', name: '4-C108', capacity: 148, type: '多媒体' },
        { campus: '成都', name: '4-C109', capacity: 130, type: '多媒体' },
        { campus: '成都', name: '4-C110', capacity: 148, type: '多媒体' },
        { campus: '成都', name: '4-C207', capacity: 130, type: '多媒体' },
        { campus: '成都', name: '4-C209', capacity: 130, type: '多媒体' },
        { campus: '成都', name: '1103', capacity: 32, type: '实验室' },
        { campus: '成都', name: '2-307', capacity: 40, type: '实验室' },
        { campus: '成都', name: '2-310', capacity: 40, type: '实验室' },
        { campus: '成都', name: '2-403', capacity: 40, type: '实验室' },
        { campus: '成都', name: '2-410', capacity: 30, type: '实验室' },
        { campus: '成都', name: '2-503', capacity: 40, type: '实验室' },
        { campus: '成都', name: '2-507', capacity: 40, type: '实验室' },
        { campus: '成都', name: '2-603', capacity: 30, type: '实验室' },
        { campus: '成都', name: '2-605', capacity: 30, type: '实验室' },
        { campus: '成都', name: '2-803', capacity: 40, type: '实验室' },
        { campus: '成都', name: '2-805', capacity: 35, type: '实验室' },
        { campus: '成都', name: '2-905', capacity: 40, type: '实验室' },
        { campus: '成都', name: '3-109B', capacity: 40, type: '实验室' },
        { campus: '成都', name: '3-121', capacity: 40, type: '实验室' },
        { campus: '成都', name: '3-125', capacity: 32, type: '实验室' },
        { campus: '成都', name: '3-126', capacity: 40, type: '实验室' },
        { campus: '成都', name: '3-128', capacity: 32, type: '实验室' },
        { campus: '成都', name: '3-223A', capacity: 30, type: '实验室' },
        { campus: '成都', name: '3-223B', capacity: 30, type: '实验室' },
        { campus: '成都', name: '3-306', capacity: 32, type: '实验室' },
        { campus: '成都', name: '3-308', capacity: 32, type: '实验室' },
        { campus: '成都', name: '3-309', capacity: 35, type: '实验室' },
        { campus: '成都', name: '3-312', capacity: 32, type: '实验室' },
        { campus: '成都', name: '4-A509', capacity: 45, type: '实验室' },
        { campus: '成都', name: '4-C310', capacity: 72, type: '实验室' },
        { campus: '成都', name: '4-C405', capacity: 74, type: '实验室' },
        { campus: '成都', name: '5-123', capacity: 32, type: '实验室' },
        { campus: '成都', name: '5-224', capacity: 30, type: '实验室' },
        { campus: '成都', name: '5-332', capacity: 40, type: '实验室' },
        { campus: '成都', name: '5-333', capacity: 40, type: '实验室' },
        { campus: '成都', name: '5-416', capacity: 40, type: '实验室' },
        { campus: '成都', name: '5-425', capacity: 32, type: '实验室' },
        { campus: '成都', name: '5-623', capacity: 60, type: '实验室' },
        { campus: '成都', name: '5-627', capacity: 58, type: '实验室' },
        { campus: '成都', name: '5-629', capacity: 50, type: '实验室' },
        { campus: '成都', name: '6-118', capacity: 56, type: '实验室' },
        { campus: '成都', name: '6-223', capacity: 32, type: '实验室' },
        { campus: '成都', name: '6-322', capacity: 32, type: '实验室' },
        { campus: '成都', name: '6-329', capacity: 35, type: '实验室' },
        { campus: '成都', name: '6-336', capacity: 30, type: '实验室' },
        { campus: '成都', name: '6-452', capacity: 36, type: '实验室' },
        { campus: '成都', name: '6-520', capacity: 35, type: '实验室' },
        { campus: '成都', name: '6-529', capacity: 35, type: '实验室' },
        { campus: '成都', name: '6-625', capacity: 40, type: '实验室' },
        { campus: '成都', name: '7-405', capacity: 60, type: '实验室' },
        { campus: '成都', name: '成都_大动物临床实训基地—实训室1', capacity: 40, type: '实验室' },
        { campus: '成都', name: '木工车间03', capacity: 40, type: '实验室' },
        { campus: '成都', name: '4-C501', capacity: 80, type: '语音室' },
        { campus: '成都', name: '4-C505', capacity: 80, type: '语音室' },
        { campus: '成都', name: '4-C507', capacity: 80, type: '语音室' },
        { campus: '成都', name: '4-C508', capacity: 80, type: '语音室' },
        // 都江堰校区
        { campus: '都江堰', name: '1213', capacity: 175, type: '多媒体' },
        { campus: '都江堰', name: '1219', capacity: 169, type: '多媒体' },
        { campus: '都江堰', name: '1302', capacity: 101, type: '多媒体' },
        { campus: '都江堰', name: '1306', capacity: 77, type: '多媒体' },
        { campus: '都江堰', name: '1313', capacity: 175, type: '多媒体' },
        { campus: '都江堰', name: '1403', capacity: 136, type: '多媒体' },
        { campus: '都江堰', name: '1505', capacity: 165, type: '多媒体' },
        { campus: '都江堰', name: '2A101', capacity: 137, type: '多媒体' },
        { campus: '都江堰', name: '2A103', capacity: 126, type: '多媒体' },
        { campus: '都江堰', name: '2A201', capacity: 137, type: '多媒体' },
        { campus: '都江堰', name: '2A301', capacity: 137, type: '多媒体' },
        { campus: '都江堰', name: '2A303', capacity: 126, type: '多媒体' },
        { campus: '都江堰', name: '2A403', capacity: 126, type: '多媒体' },
        { campus: '都江堰', name: '5503', capacity: 101, type: '多媒体' },
        { campus: '都江堰', name: '1103', capacity: 40, type: '实验室' },
        { campus: '都江堰', name: '1202', capacity: 53, type: '实验室' },
        { campus: '都江堰', name: '2C401', capacity: 45, type: '实验室' },
        { campus: '都江堰', name: '2C501', capacity: 45, type: '实验室' },
        { campus: '都江堰', name: '3302', capacity: 59, type: '实验室' },
        { campus: '都江堰', name: '3303', capacity: 59, type: '实验室' },
        { campus: '都江堰', name: '3304', capacity: 59, type: '实验室' },
        { campus: '都江堰', name: '5603', capacity: 60, type: '实验室' },
        { campus: '都江堰', name: '5604', capacity: 60, type: '实验室' },
        { campus: '都江堰', name: '实习林场', capacity: 85, type: '实验室' },
        { campus: '都江堰', name: '1203', capacity: 84, type: '语音室' },
        { campus: '都江堰', name: '1204', capacity: 84, type: '语音室' },
        // 雅安校区
        { campus: '雅安', name: '10-A102', capacity: 188, type: '多媒体' },
        { campus: '雅安', name: '10-A104', capacity: 188, type: '多媒体' },
        { campus: '雅安', name: '10-A202', capacity: 188, type: '多媒体' },
        { campus: '雅安', name: '10-A204', capacity: 188, type: '多媒体' },
        { campus: '雅安', name: '10-A209', capacity: 97, type: '多媒体' },
        { campus: '雅安', name: '10-A210', capacity: 94, type: '多媒体' },
        { campus: '雅安', name: '10-A212', capacity: 142, type: '多媒体' },
        { campus: '雅安', name: '10-A302', capacity: 188, type: '多媒体' },
        { campus: '雅安', name: '10-A304', capacity: 188, type: '多媒体' },
        { campus: '雅安', name: '10-A309', capacity: 95, type: '多媒体' },
        { campus: '雅安', name: '10-A310', capacity: 94, type: '多媒体' },
        { campus: '雅安', name: '10-A311', capacity: 91, type: '多媒体' },
        { campus: '雅安', name: '10-A312', capacity: 131, type: '多媒体' },
        { campus: '雅安', name: '10-A408', capacity: 55, type: '多媒体' },
        { campus: '雅安', name: '10-A411', capacity: 101, type: '多媒体' },
        { campus: '雅安', name: '10-A419', capacity: 78, type: '多媒体' },
        { campus: '雅安', name: '10-A604', capacity: 135, type: '多媒体' },
        { campus: '雅安', name: '10-B201', capacity: 243, type: '多媒体' },
        { campus: '雅安', name: '10-B202', capacity: 182, type: '多媒体' },
        { campus: '雅安', name: '10-B208', capacity: 168, type: '多媒体' },
        { campus: '雅安', name: '10-B209', capacity: 157, type: '多媒体' },
        { campus: '雅安', name: '10-B211', capacity: 149, type: '多媒体' },
        { campus: '雅安', name: '10-B212', capacity: 156, type: '多媒体' },
        { campus: '雅安', name: '10-B403', capacity: 174, type: '多媒体' },
        { campus: '雅安', name: '1-107', capacity: 140, type: '多媒体' },
        { campus: '雅安', name: '1-108', capacity: 74, type: '多媒体' },
        { campus: '雅安', name: '1-208', capacity: 70, type: '多媒体' },
        { campus: '雅安', name: '1-303', capacity: 153, type: '多媒体' },
        { campus: '雅安', name: '1-404', capacity: 126, type: '多媒体' },
        { campus: '雅安', name: '1-506', capacity: 76, type: '多媒体' },
        { campus: '雅安', name: '1-610', capacity: 151, type: '多媒体' },
        { campus: '雅安', name: '10-a1001', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '10-B301', capacity: 64, type: '实验室' },
        { campus: '雅安', name: '10-B302', capacity: 64, type: '实验室' },
        { campus: '雅安', name: '10-B303', capacity: 60, type: '实验室' },
        { campus: '雅安', name: '10-B304', capacity: 60, type: '实验室' },
        { campus: '雅安', name: '10-B307', capacity: 56, type: '实验室' },
        { campus: '雅安', name: '10-B308', capacity: 50, type: '实验室' },
        { campus: '雅安', name: '10-B315', capacity: 48, type: '实验室' },
        { campus: '雅安', name: '10-B410', capacity: 40, type: '实验室' },
        { campus: '雅安', name: '11-219', capacity: 55, type: '实验室' },
        { campus: '雅安', name: '1-122', capacity: 40, type: '实验室' },
        { campus: '雅安', name: '11-221', capacity: 70, type: '实验室' },
        { campus: '雅安', name: '11-307', capacity: 32, type: '实验室' },
        { campus: '雅安', name: '11-309', capacity: 32, type: '实验室' },
        { campus: '雅安', name: '1-135', capacity: 30, type: '实验室' },
        { campus: '雅安', name: '11-405', capacity: 30, type: '实验室' },
        { campus: '雅安', name: '11-605', capacity: 40, type: '实验室' },
        { campus: '雅安', name: '11-609', capacity: 40, type: '实验室' },
        { campus: '雅安', name: '11-615', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '11-617', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '11-621', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '11-705', capacity: 40, type: '实验室' },
        { campus: '雅安', name: '11-709', capacity: 36, type: '实验室' },
        { campus: '雅安', name: '11-711', capacity: 40, type: '实验室' },
        { campus: '雅安', name: '12-205', capacity: 30, type: '实验室' },
        { campus: '雅安', name: '12-221', capacity: 40, type: '实验室' },
        { campus: '雅安', name: '12-316', capacity: 30, type: '实验室' },
        { campus: '雅安', name: '12-603', capacity: 25, type: '实验室' },
        { campus: '雅安', name: '12-607', capacity: 32, type: '实验室' },
        { campus: '雅安', name: '12-616', capacity: 30, type: '实验室' },
        { campus: '雅安', name: '3-215', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '3-306', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '3-309', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '3-312', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '3-401', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '4-406', capacity: 20, type: '实验室' },
        { campus: '雅安', name: '4-505', capacity: 24, type: '实验室' },
        { campus: '雅安', name: '6-401', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '6-407', capacity: 45, type: '实验室' },
        { campus: '雅安', name: '6-501', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '6-511', capacity: 25, type: '实验室' },
        { campus: '雅安', name: '7-119', capacity: 90, type: '实验室' },
        { campus: '雅安', name: '7-412', capacity: 50, type: '实验室' },
        { campus: '雅安', name: '7-501', capacity: 40, type: '实验室' },
        { campus: '雅安', name: '8-101', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '8-106', capacity: 28, type: '实验室' },
        { campus: '雅安', name: '机电实训中心104', capacity: 45, type: '实验室' },
        { campus: '雅安', name: '机电实训中心N2-4', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '机电实训中心N2-5', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '机电实训中心N3-5', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '艺术楼1-11', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '艺术楼2-07', capacity: 40, type: '实验室' },
        { campus: '雅安', name: '艺术楼3-05', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '艺术楼3-06', capacity: 34, type: '实验室' },
        { campus: '雅安', name: '艺术楼4-05', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '艺术楼4-06', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '艺术楼4-07', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '艺术楼4-09', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '艺术楼4-10', capacity: 35, type: '实验室' },
        { campus: '雅安', name: '2校区功能训练室', capacity: 40, type: '体育馆' },
        { campus: '雅安', name: '体育馆女子健身房02', capacity: 45, type: '体育馆' },
        { campus: '雅安', name: '体育馆专业教室二', capacity: 30, type: '体育馆' },
        { campus: '雅安', name: '武术馆1', capacity: 50, type: '体育馆' },
        { campus: '雅安', name: '武术馆2', capacity: 50, type: '体育馆' },
        { campus: '雅安', name: '10-A507', capacity: 58, type: '语音室' },
        { campus: '雅安', name: '10-A508', capacity: 77, type: '语音室' },
        { campus: '雅安', name: '10-A509', capacity: 59, type: '语音室' },
        { campus: '雅安', name: '10-A515', capacity: 49, type: '语音室' },
        { campus: '雅安', name: '10-B504', capacity: 72, type: '语音室' },
        { campus: '雅安', name: '10-B507', capacity: 72, type: '语音室' },
        { campus: '雅安', name: '10-B509', capacity: 80, type: '语音室' },
        { campus: '雅安', name: '10-B510', capacity: 80, type: '语音室' },
        { campus: '雅安', name: '1校区排球场1', capacity: 45, type: '运动场' },
        { campus: '雅安', name: '1校区游泳池01', capacity: 45, type: '运动场' },
        { campus: '雅安', name: '2校区塑胶网球场1', capacity: 45, type: '运动场' }
    ];

    // --- 2. 数据处理与增强 ---
    let allRooms = [];
    const campuses = [
        { id: 'cd', name: '成都', icon: '🐼' },
        { id: 'djy', name: '都江堰', icon: '🏔️' },
        { id: 'ya', name: '雅安', icon: '🌿' }
    ];

    function generateSchedule() {
        const schedule = [];
        const courses = ['高等数学', '大学英语', 'Web开发技术', '数据结构', '马克思原理', '体育', '自习'];
        const teachers = ['张教授', '李老师', '王博士', '赵讲师', '--'];
        const slots = [
            { start: '08:00', end: '09:40', label: '第1-2节' },
            { start: '10:00', end: '11:40', label: '第3-4节' },
            { start: '14:00', end: '15:40', label: '第5-6节' },
            { start: '16:00', end: '17:40', label: '第7-8节' },
            { start: '19:00', end: '20:40', label: '第9-10节' }
        ];

        slots.forEach(slot => {
            if (Math.random() > 0.3) { 
                schedule.push({
                    time: `${slot.start} - ${slot.end}`,
                    course: courses[Math.floor(Math.random() * (courses.length - 1))],
                    teacher: teachers[Math.floor(Math.random() * (teachers.length - 1))],
                    startHour: parseInt(slot.start.split(':')[0])
                });
            }
        });
        return schedule.sort((a, b) => a.startHour - b.startHour);
    }

    function initData() {
        allRooms = rawClassroomData.map((room, index) => ({
            ...room,
            id: `room-${index}`,
            schedule: generateSchedule()
        }));
    }

    // --- 3. 页面逻辑 ---
    let currentView = 'home';
    let currentCampus = null;
    let currentFilter = 'all';

    function init() {
        initData();
        renderHome();
    }

    function updateHeader() {
        const backBtn = document.getElementById('backBtn');
        const title = document.getElementById('pageTitle');
        
        if (currentView === 'home') {
            backBtn.classList.remove('visible');
            title.textContent = '选择校区';
        } else if (currentView === 'list') {
            backBtn.classList.add('visible');
            title.textContent = `${currentCampus} - 教室列表`;
        } else if (currentView === 'detail') {
            backBtn.classList.add('visible');
            title.textContent = '教室详情';
        }
    }

    function switchView(viewId) {
        document.querySelectorAll('.view').forEach(el => el.classList.remove('active'));
        document.getElementById(viewId).classList.add('active');
        window.scrollTo(0, 0);
    }

    function goBack() {
        if (currentView === 'detail') {
            currentView = 'list';
            switchView('listView');
            updateHeader();
        } else if (currentView === 'list') {
            currentView = 'home';
            currentCampus = null;
            switchView('homeView');
            updateHeader();
        }
    }

    function renderHome() {
        const grid = document.getElementById('campusGrid');
        grid.innerHTML = campuses.map(c => {
            const count = allRooms.filter(r => r.campus === c.name).length;
            return `
            <div class="campus-card" onclick="enterCampus('${c.name}')">
                <span class="campus-icon">${c.icon}</span>
                <div class="campus-name">${c.name}校区</div>
                <div class="campus-count">${count} 间教室</div>
            </div>
        `}).join('');
    }

    window.enterCampus = function(campusName) {
        currentCampus = campusName;
        currentView = 'list';
        currentFilter = 'all';
        updateFilterUI();
        renderRoomList();
        switchView('listView');
        updateHeader();
    }

    function renderRoomList() {
        const listEl = document.getElementById('roomList');
        const emptyTip = document.getElementById('listEmptyTip');
        let filtered = allRooms.filter(r => r.campus === currentCampus);
        const nowHour = new Date().getHours();

        if (currentFilter === 'free') {
            filtered = filtered.filter(r => !isRoomBusy(r, nowHour));
        } else if (currentFilter === 'multimedia') {
            filtered = filtered.filter(r => r.type === '多媒体');
        } else if (currentFilter === 'lab') {
            filtered = filtered.filter(r => r.type === '实验室');
        } else if (currentFilter === 'large') {
            filtered = filtered.filter(r => r.capacity >= 100);
        }

        if (filtered.length === 0) {
            listEl.innerHTML = '';
            emptyTip.style.display = 'block';
            return;
        }
        emptyTip.style.display = 'none';

        listEl.innerHTML = filtered.map(room => {
            const isBusy = isRoomBusy(room, nowHour);
            return `
            <div class="room-card" onclick="showDetail('${room.id}')">
                <div class="room-top">
                    <div class="room-name">${room.name}</div>
                    <div class="status-badge ${isBusy ? 'status-busy' : 'status-free'}">
                        ${isBusy ? '使用中' : '空闲'}
                    </div>
                </div>
                <div class="room-meta">
                    <div class="room-type">${room.type}</div>
                    <div class="room-cap">👤 ${room.capacity}人</div>
                </div>
            </div>
            `;
        }).join('');
    }

    function isRoomBusy(room, currentHour) {
        return room.schedule.some(s => {
            const start = parseInt(s.time.split(':')[0]);
            const end = parseInt(s.time.split('-')[1].trim().split(':')[0]);
            return currentHour >= start && currentHour < end;
        });
    }

    window.applyFilter = function(type) {
        currentFilter = type;
        updateFilterUI();
        renderRoomList();
    }

    function updateFilterUI() {
        document.querySelectorAll('.filter-chip').forEach(chip => chip.classList.remove('active'));
        const map = { 'all': 0, 'free': 1, 'multimedia': 2, 'lab': 3, 'large': 4 };
        const chips = document.querySelectorAll('.filter-chip');
        if(chips[map[currentFilter]]) chips[map[currentFilter]].classList.add('active');
    }

    window.showDetail = function(roomId) {
        const room = allRooms.find(r => r.id === roomId);
        if (!room) return;

        currentView = 'detail';
        updateHeader();
        switchView('detailView');

        document.getElementById('detailRoomName').textContent = `${room.campus} ${room.name}`;
        document.getElementById('detailTags').innerHTML = `
            <span class="tag">${room.type}</span>
            <span class="tag">容量: ${room.capacity}</span>
            <span class="tag">今日课表</span>
        `;

        const timeline = document.getElementById('timelineContainer');
        const nowHour = new Date().getHours();
        
        const standardSlots = [
            { label: '早晨', start: '08:00', end: '09:40' },
            { label: '上午', start: '10:00', end: '11:40' },
            { label: '下午', start: '14:00', end: '15:40' },
            { label: '下午', start: '16:00', end: '17:40' },
            { label: '晚上', start: '19:00', end: '20:40' }
        ];

        let html = '';
        standardSlots.forEach(slot => {
            const course = room.schedule.find(s => s.time.startsWith(slot.start));
            const isActive = nowHour >= parseInt(slot.start.split(':')[0]) && nowHour < parseInt(slot.end.split(':')[0]);
            
            html += `
            <div class="time-block ${isActive ? 'active' : ''}">
                <div class="time-dot"></div>
                <div class="time-card">
                    <div class="time-range">${slot.label} ${slot.start}-${slot.end}</div>
                    ${course ? `
                        <div class="course-name">${course.course}</div>
                        <div class="course-info">👨‍🏫 ${course.teacher}</div>
                    ` : `
                        <div class="empty-slot">无课 / 空闲</div>
                    `}
                </div>
            </div>
            `;
        });

        timeline.innerHTML = html;
    }

    init();
</script>
</body>
</html>