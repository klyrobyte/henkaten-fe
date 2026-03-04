#!/usr/bin/env python3
"""
HENKATEN BOARD - Auto Patch Script
Jalankan: python3 apply_patch.py
Letakkan file ini di folder yang sama dengan henkatenadmin.html, dailyassignment.html, tv1.html
"""

import os, re, sys, shutil
from datetime import datetime

BACKUP_SUFFIX = f".backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

def backup(path):
    bk = path + BACKUP_SUFFIX
    shutil.copy2(path, bk)
    print(f"  ✓ Backup: {bk}")

def read(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def write(path, content):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

# ══════════════════════════════════════════════════════════
#  PATCH 1: dailyassignment.html
# ══════════════════════════════════════════════════════════

BROADCAST_FUNC = """
// ===== BROADCAST ABSENT DATA ke henkatenadmin & tv =====
function broadcastAbsentData() {
    let totalAbsen = 0;
    const absentNames = [];

    Object.values(assignments).forEach(slots => {
        slots.forEach(slot => {
            if (!slot.memberName || slot.isSubstitute) return;
            if (slot.status === 'absent') {
                totalAbsen++;
                if (!absentNames.includes(slot.memberName)) {
                    absentNames.push(slot.memberName);
                }
            }
        });
    });

    const broadcastKey = `henkaten_absent_summary_${currentDate}_${currentFactory}_${currentShift}`;
    try {
        localStorage.setItem(broadcastKey, JSON.stringify({
            totalAbsen, absentNames,
            factory: currentFactory, shift: currentShift, date: currentDate,
            timestamp: Date.now()
        }));
        localStorage.setItem('henkaten_last_update', Date.now().toString());
        console.log('[BROADCAST] Absent data sent:', { totalAbsen, absentNames });
    } catch(e) {
        console.warn('[BROADCAST] Failed to broadcast:', e);
    }
}
"""

def patch_dailyassignment(html):
    # 1. Tambah broadcastAbsentData() sebelum </script>
    if 'broadcastAbsentData' not in html:
        html = html.replace('</script>', BROADCAST_FUNC + '\n</script>', 1)
        print("  ✓ Added broadcastAbsentData() function")
    else:
        print("  ℹ broadcastAbsentData() already exists, skipping")

    # 2. Panggil broadcastAbsentData() di saveAssignments() setelah localStorage.setItem
    old_save = "localStorage.setItem('henkaten_last_update', Date.now().toString());\n        savedAssignments = JSON.parse(JSON.stringify(assignments));"
    new_save = "localStorage.setItem('henkaten_last_update', Date.now().toString());\n        broadcastAbsentData();\n        savedAssignments = JSON.parse(JSON.stringify(assignments));"
    
    if old_save in html and 'broadcastAbsentData()' not in html.split('saveAssignments')[1][:500]:
        html = html.replace(old_save, new_save, 1)
        print("  ✓ Added broadcastAbsentData() call in saveAssignments()")
    else:
        # Try alternate pattern
        old_alt = "localStorage.setItem(assignKey(), JSON.stringify(assignments));\n        localStorage.setItem('henkaten_last_update', Date.now().toString());"
        new_alt = "localStorage.setItem(assignKey(), JSON.stringify(assignments));\n        localStorage.setItem('henkaten_last_update', Date.now().toString());\n        broadcastAbsentData();"
        if old_alt in html:
            html = html.replace(old_alt, new_alt, 1)
            print("  ✓ Added broadcastAbsentData() call (alternate position)")
        else:
            print("  ⚠ Could not find saveAssignments() pattern, manual edit needed")

    return html

# ══════════════════════════════════════════════════════════
#  PATCH 2: henkatenadmin.html
# ══════════════════════════════════════════════════════════

OLD_TOTAL_ABSEN = """    // Hitung total absen (semua yg tidak hadir)
    const mpBelum  = parseInt(document.getElementById("mpBelum")?.value  || 0) || 0;
    const pCuti    = parseInt(document.getElementById("pCuti")?.value    || 0) || 0;
    const pSakit   = parseInt(document.getElementById("pSakit")?.value   || 0) || 0;
    const pIjin    = parseInt(document.getElementById("pIjin")?.value    || 0) || 0;
    const oCuti    = parseInt(document.getElementById("oCuti")?.value    || 0) || 0;
    const oSakit   = parseInt(document.getElementById("oSakit")?.value   || 0) || 0;
    const oIjin    = parseInt(document.getElementById("oIjin")?.value    || 0) || 0;
    const totalAbsen = mpBelum + pCuti + pSakit + pIjin + oCuti + oSakit + oIjin;"""

NEW_TOTAL_ABSEN = """    // Hitung total absen — gabungan dari attendance input + data dailyassignment
    const mpBelum  = parseInt(document.getElementById("mpBelum")?.value  || 0) || 0;
    const pCuti    = parseInt(document.getElementById("pCuti")?.value    || 0) || 0;
    const pSakit   = parseInt(document.getElementById("pSakit")?.value   || 0) || 0;
    const pIjin    = parseInt(document.getElementById("pIjin")?.value    || 0) || 0;
    const oCuti    = parseInt(document.getElementById("oCuti")?.value    || 0) || 0;
    const oSakit   = parseInt(document.getElementById("oSakit")?.value   || 0) || 0;
    const oIjin    = parseInt(document.getElementById("oIjin")?.value    || 0) || 0;
    const attendanceAbsen = mpBelum + pCuti + pSakit + pIjin + oCuti + oSakit + oIjin;

    // Baca data absen dari dailyassignment.html (broadcast via localStorage)
    const broadcastKey = `henkaten_absent_summary_${date}_${factory}_${currentShift}`;
    let assignmentAbsen = 0;
    try {
        const raw = localStorage.getItem(broadcastKey);
        if (raw) {
            const bd = JSON.parse(raw);
            assignmentAbsen = bd.totalAbsen || 0;
        }
    } catch(e) {}

    // Gunakan nilai terbesar antara keduanya (hindari double-count)
    const totalAbsen = Math.max(attendanceAbsen, assignmentAbsen);"""

def patch_henkatenadmin(html):
    if OLD_TOTAL_ABSEN in html:
        html = html.replace(OLD_TOTAL_ABSEN, NEW_TOTAL_ABSEN, 1)
        print("  ✓ Fixed updateOverallStatus() to read from dailyassignment broadcast")
    elif 'assignmentAbsen' not in html:
        print("  ⚠ Could not find exact pattern in updateOverallStatus()")
        print("    Manual edit needed: replace totalAbsen calculation block")
    else:
        print("  ℹ updateOverallStatus() already patched, skipping")
    return html

# ══════════════════════════════════════════════════════════
#  PATCH 3: tv1.html
# ══════════════════════════════════════════════════════════

TV_OVERALL_STATUS_HTML = """                    <!-- OVERALL STATUS PANEL TV -->
                    <div id="tvOverallPanel" style="background:linear-gradient(135deg,#0d1f3c,#1a3260,#0d1f3c);border:2px solid #1F3C88;border-radius:14px;padding:14px 16px 12px;margin-bottom:10px;box-shadow:0 6px 20px rgba(0,0,0,0.25);position:relative;overflow:hidden;">
                        <div style="position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,#4CAF50,#CDDC39,#FFC107,#F44336);border-radius:14px 14px 0 0;"></div>
                        <div style="font-family:'Orbitron',sans-serif;font-size:13px;font-weight:800;color:#fff;text-align:center;margin-bottom:12px;display:flex;align-items:center;justify-content:center;gap:8px;">
                            <span>📊</span> INDIKATOR STATUS KESELURUHAN
                        </div>
                        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:12px;">
                            <div id="tvEmotGreen" style="background:rgba(255,255,255,0.05);border:1.5px solid rgba(255,255,255,0.12);border-radius:10px;padding:10px 6px 8px;text-align:center;transition:all 0.35s;">
                                <span id="tvIconGreen" style="font-size:28px;display:block;margin-bottom:4px;filter:grayscale(0.85) opacity(0.35);transition:filter 0.35s;">🟢</span>
                                <div style="font-family:'Roboto Condensed',sans-serif;font-size:9px;font-weight:700;text-transform:uppercase;color:rgba(255,255,255,0.35);">AMAN</div>
                                <div style="font-size:8px;color:rgba(255,255,255,0.3);">Absen=0<br>MC Normal</div>
                            </div>
                            <div id="tvEmotYG" style="background:rgba(255,255,255,0.05);border:1.5px solid rgba(255,255,255,0.12);border-radius:10px;padding:10px 6px 8px;text-align:center;transition:all 0.35s;">
                                <span id="tvIconYG" style="font-size:28px;display:block;margin-bottom:4px;filter:grayscale(0.85) opacity(0.35);transition:filter 0.35s;">🟡</span>
                                <div style="font-family:'Roboto Condensed',sans-serif;font-size:9px;font-weight:700;text-transform:uppercase;color:rgba(255,255,255,0.35);">PERHATIAN</div>
                                <div style="font-size:8px;color:rgba(255,255,255,0.3);">Absen=1<br>MC Normal</div>
                            </div>
                            <div id="tvEmotYellow" style="background:rgba(255,255,255,0.05);border:1.5px solid rgba(255,255,255,0.12);border-radius:10px;padding:10px 6px 8px;text-align:center;transition:all 0.35s;">
                                <span id="tvIconYellow" style="font-size:28px;display:block;margin-bottom:4px;filter:grayscale(0.85) opacity(0.35);transition:filter 0.35s;">⚠️</span>
                                <div style="font-family:'Roboto Condensed',sans-serif;font-size:9px;font-weight:700;text-transform:uppercase;color:rgba(255,255,255,0.35);">KHUSUS</div>
                                <div style="font-size:8px;color:rgba(255,255,255,0.3);">Absen 2-3<br>MC Perhatian</div>
                            </div>
                            <div id="tvEmotRed" style="background:rgba(255,255,255,0.05);border:1.5px solid rgba(255,255,255,0.12);border-radius:10px;padding:10px 6px 8px;text-align:center;transition:all 0.35s;">
                                <span id="tvIconRed" style="font-size:28px;display:block;margin-bottom:4px;filter:grayscale(0.85) opacity(0.35);transition:filter 0.35s;">🔴</span>
                                <div style="font-family:'Roboto Condensed',sans-serif;font-size:9px;font-weight:700;text-transform:uppercase;color:rgba(255,255,255,0.35);">BAHAYA</div>
                                <div style="font-size:8px;color:rgba(255,255,255,0.3);">Absen≥4<br>MC Problem</div>
                            </div>
                        </div>
                        <div id="tvStatusChip" style="display:flex;align-items:center;justify-content:center;gap:6px;padding:5px 10px;border-radius:20px;font-family:'Roboto Condensed',sans-serif;font-size:11px;font-weight:700;letter-spacing:0.8px;text-transform:uppercase;background:rgba(76,175,80,0.25);color:#81C784;border:1px solid #4CAF50;transition:all 0.4s;">⏳ Loading...</div>
                        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;border-top:1px solid rgba(255,255,255,0.1);padding-top:10px;margin-top:10px;">
                            <div style="text-align:center;background:rgba(0,0,0,0.2);border-radius:7px;padding:5px 4px;">
                                <div id="tvAbsenCount" style="font-family:'Orbitron',sans-serif;font-size:16px;font-weight:700;color:#fff;">-</div>
                                <div style="font-family:'Roboto Condensed',sans-serif;font-size:8px;color:rgba(255,255,255,0.5);text-transform:uppercase;">Total Absen</div>
                            </div>
                            <div style="text-align:center;background:rgba(0,0,0,0.2);border-radius:7px;padding:5px 4px;">
                                <div id="tvMCProblem" style="font-family:'Orbitron',sans-serif;font-size:16px;font-weight:700;color:#fff;">-</div>
                                <div style="font-family:'Roboto Condensed',sans-serif;font-size:8px;color:rgba(255,255,255,0.5);text-transform:uppercase;">MC Problem</div>
                            </div>
                            <div style="text-align:center;background:rgba(0,0,0,0.2);border-radius:7px;padding:5px 4px;">
                                <div id="tvOpenLog" style="font-family:'Orbitron',sans-serif;font-size:16px;font-weight:700;color:#fff;">-</div>
                                <div style="font-family:'Roboto Condensed',sans-serif;font-size:8px;color:rgba(255,255,255,0.5);text-transform:uppercase;">Log Open</div>
                            </div>
                        </div>
                    </div>
"""

TV_UPDATE_OVERALL_FUNC = """
// ===== OVERALL STATUS - TV VERSION =====
async function updateOverallStatus() {
    const factory = document.getElementById("factorySelect").value;
    const date = document.getElementById("tanggalHari").value;

    // Baca data absen dari dailyassignment broadcast
    const broadcastKey = `henkaten_absent_summary_${date}_${factory}_${currentShift}`;
    let totalAbsen = 0;
    try {
        const raw = localStorage.getItem(broadcastKey);
        if (raw) {
            const bd = JSON.parse(raw);
            totalAbsen = bd.totalAbsen || 0;
        }
    } catch(e) {}

    // MC problem dari status
    let problemMachines = 0;
    let totalMachinesCount = 0;
    (factoryConfig[factory] || []).forEach(g => {
        if (!g.title.includes("Key Persons")) totalMachinesCount += g.machines.length;
    });
    for (let i = 1; i <= totalMachinesCount; i++) {
        try {
            const status = await idbKeyval.get(getKey("status-" + i));
            if (status && status !== "normal") problemMachines++;
        } catch(e) {}
    }

    // Open log count
    let openProblems = 0;
    try {
        const logs = await idbKeyval.get(getKey("logData")) || [];
        const todayLogs = logs.filter(log => log.tanggal === date);
        openProblems = todayLogs.filter(l => l.status === "open" || !l.waktu_selesai).length;
    } catch(e) {}

    // Update counter display
    const ea = document.getElementById("tvAbsenCount");
    const em = document.getElementById("tvMCProblem");
    const el = document.getElementById("tvOpenLog");
    if (ea) ea.textContent = totalAbsen;
    if (em) em.textContent = problemMachines;
    if (el) el.textContent = openProblems;

    // Level: 0=green, 1=yellowgreen, 2=yellow, 3=red
    let level = 0;
    if (totalAbsen >= 4 || problemMachines >= 2 || openProblems >= 3) level = 3;
    else if (totalAbsen >= 2 || problemMachines >= 1 || openProblems >= 1) level = 2;
    else if (totalAbsen === 1) level = 1;

    const cardIds  = ["tvEmotGreen","tvEmotYG","tvEmotYellow","tvEmotRed"];
    const iconIds  = ["tvIconGreen","tvIconYG","tvIconYellow","tvIconRed"];
    const borders  = ["#4CAF50","#8BC34A","#FFC107","#F44336"];
    const bgs      = ["rgba(76,175,80,0.15)","rgba(139,195,74,0.15)","rgba(255,193,7,0.15)","rgba(244,67,54,0.18)"];
    const chipCfg  = [
        { bg:"rgba(76,175,80,0.25)",  color:"#81C784", border:"#4CAF50", text:"🟢 AMAN — Absen 0 & MC Normal" },
        { bg:"rgba(139,195,74,0.2)",  color:"#AED581", border:"#8BC34A", text:"🟡 PERHATIAN RINGAN — Absen 1 & MC Normal" },
        { bg:"rgba(255,193,7,0.2)",   color:"#FFD54F", border:"#FFC107", text:"⚠️ PERHATIAN KHUSUS — Absen 2-3 & MC Perlu Perhatian" },
        { bg:"rgba(244,67,54,0.25)",  color:"#EF9A9A", border:"#F44336", text:"🔴 BAHAYA — Absen ≥4 atau MC Problem" }
    ];

    cardIds.forEach((id, i) => {
        const card = document.getElementById(id);
        const icon = document.getElementById(iconIds[i]);
        if (!card) return;
        if (i === level) {
            card.style.borderColor = borders[i];
            card.style.background  = bgs[i];
            if (icon) icon.style.filter = "grayscale(0) opacity(1)";
        } else {
            card.style.borderColor = "rgba(255,255,255,0.12)";
            card.style.background  = "rgba(255,255,255,0.05)";
            if (icon) icon.style.filter = "grayscale(0.85) opacity(0.35)";
        }
    });

    const chip = document.getElementById("tvStatusChip");
    if (chip) {
        const c = chipCfg[level];
        chip.style.background   = c.bg;
        chip.style.color        = c.color;
        chip.style.borderColor  = c.border;
        chip.textContent        = c.text;
    }
}
"""

def patch_tv1(html):
    # 1. Fix loadAssignmentData -> loadAllData in storage listener (second one, after startApplication)
    count_replaced = 0
    
    # Fix in storage event listener
    old_storage = """    if (e.key === 'henkaten_last_update' || e.key?.startsWith('henkaten_assign_')) {
        console.log('[SYNC] Perubahan terdeteksi, memuat ulang data...');
        loadAssignmentData(); // fungsi yang sudah ada untuk load data penugasan
        showSyncNotification(); // opsional: tampilkan notif kecil
    }"""
    new_storage = """    if (e.key === 'henkaten_last_update' || e.key?.startsWith('henkaten_assign_')) {
        console.log('[SYNC] Perubahan terdeteksi, memuat ulang data...');
        loadAllData(); // fixed: was loadAssignmentData (undefined)
        showSyncNotification();
    }"""
    if old_storage in html:
        html = html.replace(old_storage, new_storage)
        count_replaced += 1
        print("  ✓ Fixed loadAssignmentData() in storage listener")

    # Fix in setInterval at bottom
    old_interval = """        loadAssignmentData();"""
    new_interval = """        loadAllData(); // fixed: was loadAssignmentData (undefined)"""
    if old_interval in html:
        html = html.replace(old_interval, new_interval, 1)
        count_replaced += 1
        print("  ✓ Fixed loadAssignmentData() in setInterval")
    
    if count_replaced == 0:
        print("  ℹ loadAssignmentData references already fixed or not found")

    # 2. Add Overall Status Panel HTML before Report Summary
    report_summary_anchor = """                    <!-- REPORT SUMMARY -->
                    <div class="box report-summary-box">"""
    if report_summary_anchor in html and 'tvOverallPanel' not in html:
        html = html.replace(report_summary_anchor, TV_OVERALL_STATUS_HTML + report_summary_anchor)
        print("  ✓ Added Overall Status Panel HTML")
    elif 'tvOverallPanel' in html:
        print("  ℹ Overall Status Panel already exists")
    else:
        # Try simpler anchor
        alt_anchor = '<!-- REPORT SUMMARY -->'
        if alt_anchor in html and 'tvOverallPanel' not in html:
            html = html.replace(alt_anchor, TV_OVERALL_STATUS_HTML + alt_anchor)
            print("  ✓ Added Overall Status Panel HTML (alt anchor)")
        else:
            print("  ⚠ Could not find Report Summary anchor for TV, trying fallback")
            fallback_anchor = '<div class="box report-summary-box">'
            if fallback_anchor in html and 'tvOverallPanel' not in html:
                html = html.replace(fallback_anchor, TV_OVERALL_STATUS_HTML + fallback_anchor, 1)
                print("  ✓ Added Overall Status Panel HTML (fallback anchor)")

    # 3. Add updateOverallStatus() function
    if 'async function updateOverallStatus' not in html:
        html = html.replace('</script>', TV_UPDATE_OVERALL_FUNC + '\n</script>', 1)
        print("  ✓ Added updateOverallStatus() function")
    else:
        print("  ℹ updateOverallStatus() already exists")

    # 4. Call updateOverallStatus() after buatDiagram() in loadAllData
    old_buat = "    await buatDiagram();\n    \n    console.log('Load complete');"
    new_buat = "    await buatDiagram();\n    await updateOverallStatus();\n    \n    console.log('Load complete');"
    if old_buat in html:
        html = html.replace(old_buat, new_buat, 1)
        print("  ✓ Added updateOverallStatus() call in loadAllData()")
    else:
        old_buat2 = "    await buatDiagram();\n    \n    console.log"
        new_buat2 = "    await buatDiagram();\n    await updateOverallStatus();\n    \n    console.log"
        if old_buat2 in html and 'updateOverallStatus' not in html.split('buatDiagram')[1][:100]:
            html = html.replace(old_buat2, new_buat2, 1)
            print("  ✓ Added updateOverallStatus() call (alt pattern)")
        else:
            print("  ℹ updateOverallStatus() call may already exist or pattern not found")

    # 5. Add updateOverallStatus to setInterval refresh
    old_interval_block = """    setInterval(() => {
        updateMachineLights();
        refreshLogTable();
        generateDetailedReport();
        updateReportSummary();
        buatDiagram();
    }, 10000);"""
    new_interval_block = """    setInterval(() => {
        updateMachineLights();
        refreshLogTable();
        generateDetailedReport();
        updateReportSummary();
        buatDiagram();
        updateOverallStatus();
    }, 10000);"""
    if old_interval_block in html:
        html = html.replace(old_interval_block, new_interval_block)
        print("  ✓ Added updateOverallStatus() to refresh interval")

    return html


# ══════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════

def main():
    files = {
        'dailyassignment.html': patch_dailyassignment,
        'henkatenadmin.html':   patch_henkatenadmin,
        'tv1.html':             patch_tv1
    }

    print("=" * 60)
    print("HENKATEN BOARD - Auto Patch Script")
    print("=" * 60)

    for filename, patch_func in files.items():
        if not os.path.exists(filename):
            print(f"\n❌ {filename} not found! Skipping.")
            continue

        print(f"\n📄 Patching {filename}...")
        backup(filename)
        try:
            content = read(filename)
            patched = patch_func(content)
            write(filename, patched)
            print(f"  ✅ {filename} patched successfully!")
        except Exception as e:
            print(f"  ❌ Error patching {filename}: {e}")
            import traceback; traceback.print_exc()

    print("\n" + "=" * 60)
    print("✅ Patch complete!")
    print("\nCara verifikasi:")
    print("1. Buka dailyassignment.html → tandai member absen → klik Simpan")
    print("2. Buka henkatenadmin.html → lihat Overall Status Panel")
    print("3. Panel seharusnya update sesuai jumlah absen dari dailyassignment")
    print("=" * 60)

if __name__ == '__main__':
    main()