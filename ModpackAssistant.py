from datetime import datetime
import json
import os
import msvcrt
import re
import shutil
import zipfile

version_path = '.minecraft/versions'

CLIENT_MODIDS = {
    'imblocker',
    'sodium',
    'voxy',
    'watermedia',
    'zergatulfreecam',
}

# 等待按键
def wait_key(valid_keys=None, prompt=None):
    while True:
        key = msvcrt.getch()
        try:
            key_str = key.decode('utf-8').lower()
        except UnicodeDecodeError:
            continue
        if valid_keys is None or key_str in valid_keys:
            return key_str
        if prompt:
            print(prompt, end='')

# 导出mod列表
def dumpModList(version, format):
    mods_dir = os.path.join(version_path, version, 'mods')
    if not os.path.isdir(mods_dir):
        print('\nmods 目录不存在: %s' % mods_dir)
        return

    mod_files = [f for f in os.listdir(mods_dir) if f.endswith('.jar')]
    mod_files.sort()

    with open('mod列表.txt', 'w', encoding='utf-8') as f:
        for mod_file in mod_files:
            mod_name = os.path.splitext(mod_file)[0]
            match format:
                case 'markdown': f.write('- %s\n' % mod_name)
                case 'txt': f.write('%s\n' % mod_name)

    print('\nmod列表.txt 已生成，共 %d 个模组' % len(mod_files))

# 导出mod文件夹
def dumpModZip(version, filter=None):
    mods_dir = os.path.join(version_path, version, 'mods')
    if not os.path.isdir(mods_dir):
        print('mods 目录不存在: %s' % mods_dir)
        return

    if filter == 'jar':
        files = [(os.path.join(mods_dir, f), f) for f in os.listdir(mods_dir) if f.endswith('.jar')]
    else:
        files = []
        for root, _, filenames in os.walk(mods_dir):
            for fn in filenames:
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, mods_dir)
                files.append((full, rel))

    total = len(files)

    with zipfile.ZipFile('mods.zip', 'w', zipfile.ZIP_DEFLATED) as zf:
        for i, (fp, an) in enumerate(files):
            zf.write(fp, an)
            pct = (i + 1) / total
            bar = '█' * int(pct * 20) + '░' * (20 - int(pct * 20))
            print('\r打包中 [%s] %d/%d' % (bar, i+1, total), end='')

    print('\nmods.zip 已生成')

# 获取modID
def getModId(mod):
    with zipfile.ZipFile(mod, 'r') as zf:
        try:
            data = json.loads(zf.read('fabric.mod.json'))
            return data['id']
        except (KeyError, json.JSONDecodeError):
            pass

        try:
            toml = zf.read('META-INF/neoforge.mods.toml').decode('utf-8')
            m = re.search(r'modId\s*=\s*"([^"]+)"', toml)
            if m:
                return m.group(1)
        except KeyError:
            pass

    print('%s 的ModId获取失败，默认复制' % os.path.basename(mod))

# 制作服务端
def makeServer(version, environment):
    print('\n是否要创建压缩文件？（Y/N）')
    key = wait_key({'y', 'n'})
    do_zip = (key == 'y')

    server_dir = 'server'
    if os.path.exists(server_dir):
        shutil.rmtree(server_dir)
    os.makedirs(server_dir)

    template_dir = os.path.join('server-template', environment)
    for item in os.listdir(template_dir):
        src = os.path.join(template_dir, item)
        dst = os.path.join(server_dir, item)
        if os.path.isdir(src):
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)
    print('\n模板文件已复制')

    version_dir = os.path.join(version_path, version)
    for folder in ['config', 'data', 'defaultconfigs', 'schematics']:
        src = os.path.join(version_dir, folder)
        if os.path.isdir(src):
            dst = os.path.join(server_dir, folder)
            shutil.copytree(src, dst, dirs_exist_ok=True)
    print('\n版本文件夹已复制\n')

    server_mods = os.path.join(server_dir, 'mods')
    os.makedirs(server_mods, exist_ok=True)

    mods_dir = os.path.join(version_dir, 'mods')
    jar_files = [f for f in os.listdir(mods_dir) if f.endswith('.jar')]
    copied = 0
    skipped = 0
    for f in jar_files:
        filepath = os.path.join(mods_dir, f)
        mid = getModId(filepath)
        if mid and mid in CLIENT_MODIDS:
            print('跳过客户端mod: %s' % f)
            skipped += 1
        else:
            shutil.copy2(filepath, server_mods)
            copied += 1
    print('\n已复制 %d 个mod，跳过 %d 个客户端mod' % (copied, skipped))

    if do_zip:
        files = []
        for root, _, filenames in os.walk(server_dir):
            for fn in filenames:
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, server_dir)
                files.append((full, rel))

        total = len(files)
        with zipfile.ZipFile('server.zip', 'w', zipfile.ZIP_DEFLATED) as zf:
            for i, (fp, an) in enumerate(files):
                zf.write(fp, an)
                pct = (i + 1) / total
                bar = '█' * int(pct * 20) + '░' * (20 - int(pct * 20))
                print('\r打包中 [%s] %d/%d' % (bar, i+1, total), end='')

        print('\nserver.zip 已生成')
        shutil.rmtree(server_dir)
        print('\n已移除临时打包文件夹')
    else:
        print('\nserver 文件夹已准备完毕')

# 制作客户端
# def makeClient(version)

# 更新mod文档
def updateModList(version, document_path):
    mods_dir = os.path.join(version_path, version, 'mods')
    if not os.path.isdir(mods_dir):
        print('\nmods 目录不存在: %s' % mods_dir)
        return

    new_files = [os.path.splitext(f)[0] for f in os.listdir(mods_dir) if f.endswith('.jar')]
    new_files.sort()

    with open(document_path, 'r', encoding='utf-8') as f:
        doc_lines = f.readlines()

    old_list_start = None
    old_list_end = None
    for i, line in enumerate(doc_lines):
        if line.strip() == '## 实时mod列表':
            old_list_start = i + 2
        elif old_list_start is not None and line.strip() == '---':
            old_list_end = i
            break

    old_files = []
    if old_list_start is not None:
        for line in doc_lines[old_list_start:old_list_end]:
            stripped = line.strip()
            if stripped.startswith('- '):
                old_files.append(stripped[2:])
    old_files.sort()

    added_files = [f for f in new_files if f not in old_files]
    removed_files = [f for f in old_files if f not in new_files]

    print('\n========== 实时mod列表 [%d 个] ==========' % len(new_files))
    for f in new_files:
        print('  - %s' % f)

    if added_files:
        print('\n[增加] %d 个:' % len(added_files))
        for f in added_files:
            print('  + %s' % f)
    if removed_files:
        print('\n[减少] %d 个:' % len(removed_files))
        for f in removed_files:
            print('  - %s' % f)
    if not added_files and not removed_files:
        print('\n无变动')
        return

    for i in range(3):
        print('\n\n是否确认将以上改变写入文档？（Y/N）')
        print('第%d次确认，共3次' % int(i+1) )
        key = wait_key(valid_keys={'y', 'n', 'q'})
        if key == 'q':
            print('\n已取消')
            return
        if key == 'n':
            print('\n已取消')
            return

    ts_file = datetime.now().strftime('%y%m%d-%H%M')
    bak_path = document_path.replace('.md', '-%s.bak.md' % ts_file)
    shutil.copy2(document_path, bak_path)
    print('\n已生成备份: %s' % bak_path)

    now = datetime.now()
    ts = '%d.%d.%d - %02d:%02d' % (now.year, now.month, now.day, now.hour, now.minute)
    doc_lines[old_list_start - 1] = '#### %s\n' % ts

    new_list_lines = ['- %s\n' % f for f in new_files]
    doc_lines[old_list_start:old_list_end] = new_list_lines

    change_lines = []
    change_lines.append('---\n')
    change_lines.append('### %s\n' % ts)
    if added_files:
        change_lines.append('#### 增加\n')
        for f in added_files:
            change_lines.append('- %s\n' % f)
    if removed_files:
        change_lines.append('#### 减少\n')
        for f in removed_files:
            change_lines.append('- %s\n' % f)


    doc_lines.extend(change_lines)

    with open(document_path, 'w', encoding='utf-8') as f:
        f.writelines(doc_lines)

    print('文档已更新: %s' % document_path)

# 第三级菜单：维护文档操作
def docMenu(version):
    while True:
        print('\n\n========== 文档维护 ==========')
        print('1: 同步Mod改动 (EBL-mod改动.md)')
        print('Q: 返回上级')

        key = wait_key(valid_keys={'1', 'q'})
        if key == 'q': break
        if key == '1': updateModList(version, 'EBL-mod改动.md')

# 第三级菜单：导入导出操作
def ioMenu(version):
    while True:
        print('\n\n========== 导入/导出 ==========')
        print('1: 导出Mod列表（markdown格式）')
        print('2: 导出Mod列表（txt格式）')
        print('3: 导出Mod文件夹并生成压缩文件（仅包含jar文件）')
        print('4: 导出Mod文件夹并生成压缩文件（所有文件）')
        print('5: 导出服务端（测试环境）')
        print('6: 导出服务端（发布环境）')
        print('7: 导出客户端（测试环境）')
        print('8: 导出客户端（发布环境）')
        print('Q: 返回上级')

        key = wait_key(valid_keys={'1','2','3','4','5','6','7','8','q'})
        match key:
            case 'q': break
            case '1': dumpModList(version, 'markdown')
            case '2': dumpModList(version, 'txt')
            case '3': dumpModZip(version, 'jar')
            case '4': dumpModZip(version)
            case '5': makeServer(version, 'dev')
            case '6': makeServer(version, 'release')
            case '7': print('\n导出客户端功能开发中')
            case '8': print('\n导出客户端功能开发中')


if __name__ == '__main__':
    version_files = os.listdir(version_path)

    # ===== 一级菜单：选择版本 =====
    while True:
        print('\n\n========== 版本选择 ==========')
        for i in range(len(version_files)):
            print('%d: %s' % (i+1, version_files[i]))
        print('Q: 退出')

        valid = {str(i+1) for i in range(len(version_files))} | {'q'}
        key = wait_key(valid_keys=valid)
        if key == 'q':
            print('\n退出')
            break

        idx = int(key) - 1
        version = version_files[idx]
        print('\n已选择版本: %s' % version)

        # ===== 二级菜单：版本操作 =====
        while True:
            print('\n\n---------- %s ----------' % version)
            print('1: 进入文档维护菜单')
            print('2: 进入导入导出菜单')
            print('Q: 返回上级')

            key = wait_key(valid_keys={'1','2','q'})
            match key:
                case 'q': break
                case '1': docMenu(version)
                case '2': ioMenu(version)
