import os
import shutil

def organize_files():
    # Create necessary directories
    os.makedirs('backend/static/uploads', exist_ok=True)
    os.makedirs('backend/templates', exist_ok=True)
    
    # Move HTML files to templates directory
    for file in os.listdir('.'):
        if file.endswith('.html') and os.path.isfile(file):
            shutil.move(file, os.path.join('backend/templates', file))
            print(f'Moved {file} to backend/templates/')
    
    # Move static files (CSS, JS, images)
    for folder in ['css', 'js', 'images']:
        if os.path.exists(folder):
            dest = f'backend/static/{folder}'
            os.makedirs(dest, exist_ok=True)
            for item in os.listdir(folder):
                s = os.path.join(folder, item)
                d = os.path.join(dest, item)
                
                # Skip if destination already exists
                if os.path.exists(d):
                    print(f'Skipped {s} (already exists in destination)')
                    continue
                    
                if os.path.isdir(s):
                    shutil.copytree(s, d, dirs_exist_ok=True)
                else:
                    shutil.copy2(s, d)
                print(f'Moved {s} to {d}')
    
    print("\nتم تنظيم الملفات بنجاح!")
    print("يمكنك الآن تشغيل التطبيق باستخدام ملف run.bat")

if __name__ == '__main__':
    organize_files()
