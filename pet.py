import tkinter as tk
import random
import threading
import math
from datetime import datetime

class DesktopPet:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("桌面小宠物")
        
        # 设置窗口无边框、置顶、透明背景
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", "#FF69B4")
        self.root.configure(bg="#FF69B4")
        
        # 获取屏幕尺寸
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        
        # 宠物位置和移动
        self.x = random.randint(100, self.screen_width - 200)
        self.y = self.screen_height - 250
        self.direction = random.choice(["left", "right"])  # 移动方向
        self.speed = 2  # 移动速度
        self.is_moving = True  # 是否在移动
        self.move_timer = 0
        self.pause_until = 0
        
        # 拖动相关变量
        self.drag_data = {"x": 0, "y": 0}
        self.dragging = False
        
        # 动画相关
        self.blink = False
        self.tail_angle = 0
        self.leg_phase = 0  # 腿部动画阶段
        self.bounce = 0
        self.ear_wiggle = 0
        
        # 行为状态
        self.state = "walking"  # walking, sitting, playing, sleeping
        self.state_timer = 0
        
        # 对话内容
        self.greetings = [
            "你好呀！今天过得怎么样？",
            "主人好！想我了吗？",
            "嗨～我在这里陪你哦！",
            "今天也要加油鸭！",
            "主人，该休息一下啦！",
            "喵～找我有什么事吗？",
            "我一直都在哦！",
            "嘿嘿，我来巡游啦～"
        ]
        
        self.random_talks = [
            "我有点困了...zzZ",
            "主人在忙什么呢？",
            "要不要喝杯水？",
            "我看到你笑了！",
            "今天天气真好呀～",
            "偷偷告诉你，我最喜欢你了！",
            "记得按时吃饭哦！",
            "工作累了就休息一下吧",
            "我会一直陪着你的",
            "我要去巡逻啦～",
            "这边有什么好玩的？",
            "我要去找零食！",
            "溜达溜达～",
            "主人在干嘛呢？"
        ]
        
        self.time_talks = {
            "morning": ["早上好！新的一天开始了！", "早安～今天也要元气满满哦！"],
            "noon": ["中午啦！该吃饭了！", "午餐时间到！别饿着自己～"],
            "afternoon": ["下午好！困了就休息一下吧", "下午茶时间？"],
            "evening": ["晚上好！今天辛苦了！", "夜深了，早点休息哦～"],
            "night": ["这么晚还不睡吗？", "熬夜对身体不好哦～"]
        }
        
        # 颜色配置 - 更丰富的颜色
        self.colors = {
            "body": "#FF8C42",
            "body_dark": "#E67A30",
            "belly": "#FFD4A8",
            "ears_outer": "#FF6B35",
            "ears_inner": "#FFB5B5",
            "eyes": "#4A90D9",
            "eyes_pupil": "#1A1A1A",
            "nose": "#FF69B4",
            "mouth": "#FF4444",
            "whiskers": "#666666",
            "paws": "#FFD4A8",
            "tail": "#FF8C42",
            "cheeks": "#FFB5B5"
        }
        
        self.create_pet()
        self.create_menu()
        self.animate()
        self.auto_move()
        self.auto_talk()
        self.random_behavior()
        
    def create_pet(self):
        """创建宠物主体"""
        self.pet_frame = tk.Frame(self.root, bg="#FF69B4")
        self.pet_frame.pack()
        
        # 对话气泡（初始隐藏）
        self.bubble_frame = tk.Frame(self.pet_frame, bg="#FF69B4")
        
        self.bubble_label = tk.Label(
            self.bubble_frame,
            text="",
            font=("微软雅黑", 10, "bold"),
            bg="#FFFFDD",
            fg="#FF4488",
            padx=12,
            pady=8,
            wraplength=180,
            relief="solid",
            bd=1
        )
        self.bubble_label.pack()
        
        # 画布绘制宠物
        self.canvas = tk.Canvas(
            self.pet_frame, 
            width=160, 
            height=160, 
            bg="#FF69B4",
            highlightthickness=0
        )
        self.canvas.pack()
        
        # 绘制宠物
        self.draw_pet()
        
        # 绑定事件
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Double-Button-1>", self.on_double_click)
        self.canvas.bind("<Button-3>", self.show_menu)
        
        # 设置窗口位置
        self.root.geometry(f"+{int(self.x)}+{int(self.y)}")
        
    def draw_pet(self):
        """绘制彩色宠物"""
        self.canvas.delete("all")
        c = self.canvas
        colors = self.colors
        
        # 计算动画
        bounce_y = self.bounce
        leg_offset = math.sin(self.leg_phase) * 8 if self.state == "walking" else 0
        
        # 根据方向决定是否翻转
        flip = self.direction == "left"
        
        def x_pos(x):
            return 160 - x if flip else x
        
        # 尾巴
        tail_sway = math.sin(self.tail_angle) * 12
        tail_x = x_pos(130) + (tail_sway if not flip else -tail_sway)
        c.create_line(x_pos(115), 100 + bounce_y, tail_x, 70 + bounce_y, 
                     fill=colors["tail"], width=8, smooth=True)
        c.create_oval(tail_x-6, 65 + bounce_y, tail_x+6, 77 + bounce_y, 
                     fill=colors["tail"], outline="")
        
        # 后腿
        leg_y = 130 + bounce_y
        # 左后腿
        c.create_oval(x_pos(50)-8, leg_y - leg_offset, x_pos(50)+8, leg_y + 15 - leg_offset, 
                     fill=colors["body"], outline=colors["body_dark"], width=2)
        c.create_oval(x_pos(50)-5, leg_y + 10 - leg_offset, x_pos(50)+5, leg_y + 20 - leg_offset, 
                     fill=colors["paws"], outline=colors["body_dark"], width=1)
        # 右后腿
        c.create_oval(x_pos(95)-8, leg_y + leg_offset, x_pos(95)+8, leg_y + 15 + leg_offset, 
                     fill=colors["body"], outline=colors["body_dark"], width=2)
        c.create_oval(x_pos(95)-5, leg_y + 10 + leg_offset, x_pos(95)+5, leg_y + 20 + leg_offset, 
                     fill=colors["paws"], outline=colors["body_dark"], width=1)
        
        # 身体
        c.create_oval(x_pos(35), 80 + bounce_y, x_pos(115), 135 + bounce_y, 
                     fill=colors["body"], outline=colors["body_dark"], width=2)
        
        # 肚子
        c.create_oval(x_pos(50), 95 + bounce_y, x_pos(100), 130 + bounce_y, 
                     fill=colors["belly"], outline="")
        
        # 前腿
        front_leg_offset = -leg_offset if self.state == "walking" else 0
        c.create_oval(x_pos(42)-7, 120 + bounce_y + front_leg_offset, 
                     x_pos(42)+7, 140 + bounce_y + front_leg_offset, 
                     fill=colors["paws"], outline=colors["body_dark"], width=2)
        c.create_oval(x_pos(102)-7, 120 + bounce_y - front_leg_offset, 
                     x_pos(102)+7, 140 + bounce_y - front_leg_offset, 
                     fill=colors["paws"], outline=colors["body_dark"], width=2)
        
        # 耳朵（带摆动）
        ear_w = math.sin(self.ear_wiggle) * 3
        # 左耳
        c.create_polygon(x_pos(50), 65 + bounce_y, x_pos(40) + ear_w, 35 + bounce_y, x_pos(65), 55 + bounce_y,
                        fill=colors["ears_outer"], outline=colors["body_dark"], width=2)
        c.create_polygon(x_pos(52), 62 + bounce_y, x_pos(43) + ear_w, 40 + bounce_y, x_pos(63), 56 + bounce_y,
                        fill=colors["ears_inner"], outline="")
        
        # 右耳
        c.create_polygon(x_pos(100), 65 + bounce_y, x_pos(110) - ear_w, 35 + bounce_y, x_pos(85), 55 + bounce_y,
                        fill=colors["ears_outer"], outline=colors["body_dark"], width=2)
        c.create_polygon(x_pos(98), 62 + bounce_y, x_pos(107) - ear_w, 40 + bounce_y, x_pos(87), 56 + bounce_y,
                        fill=colors["ears_inner"], outline="")
        
        # 头部
        c.create_oval(x_pos(35), 50 + bounce_y, x_pos(115), 105 + bounce_y, 
                     fill=colors["body"], outline=colors["body_dark"], width=2)
        
        # 脸颊
        c.create_oval(x_pos(38), 80 + bounce_y, x_pos(55), 92 + bounce_y, 
                     fill=colors["cheeks"], outline="")
        c.create_oval(x_pos(95), 80 + bounce_y, x_pos(112), 92 + bounce_y, 
                     fill=colors["cheeks"], outline="")
        
        # 眼睛
        if not self.blink:
            eye_x1, eye_x2 = (x_pos(50), x_pos(65)) if not flip else (x_pos(85), x_pos(100))
            eye_x3, eye_x4 = (x_pos(85), x_pos(100)) if not flip else (x_pos(50), x_pos(65))
            
            # 左眼
            c.create_oval(eye_x1, 65 + bounce_y, eye_x2, 82 + bounce_y, 
                         fill="white", outline=colors["body_dark"], width=1)
            c.create_oval(eye_x1+4, 69 + bounce_y, eye_x2-4, 79 + bounce_y, 
                         fill=colors["eyes"], outline="")
            c.create_oval(eye_x1+6, 71 + bounce_y, eye_x2-6, 77 + bounce_y, 
                         fill=colors["eyes_pupil"], outline="")
            c.create_oval(eye_x1+7, 70 + bounce_y, eye_x1+9, 72 + bounce_y, 
                         fill="white", outline="")
            
            # 右眼
            c.create_oval(eye_x3, 65 + bounce_y, eye_x4, 82 + bounce_y, 
                         fill="white", outline=colors["body_dark"], width=1)
            c.create_oval(eye_x3+4, 69 + bounce_y, eye_x4-4, 79 + bounce_y, 
                         fill=colors["eyes"], outline="")
            c.create_oval(eye_x3+6, 71 + bounce_y, eye_x4-6, 77 + bounce_y, 
                         fill=colors["eyes_pupil"], outline="")
            c.create_oval(eye_x3+7, 70 + bounce_y, eye_x3+9, 72 + bounce_y, 
                         fill="white", outline="")
        else:
            c.create_arc(x_pos(50), 68 + bounce_y, x_pos(65), 83 + bounce_y, 
                        start=0, extent=-180, fill="", outline=colors["body_dark"], width=2)
            c.create_arc(x_pos(85), 68 + bounce_y, x_pos(100), 83 + bounce_y, 
                        start=0, extent=-180, fill="", outline=colors["body_dark"], width=2)
        
        # 鼻子
        c.create_polygon(x_pos(75), 82 + bounce_y, x_pos(72), 87 + bounce_y, x_pos(78), 87 + bounce_y,
                        fill=colors["nose"], outline="")
        
        # 嘴巴
        c.create_arc(x_pos(65), 85 + bounce_y, x_pos(75), 95 + bounce_y, 
                    start=0, extent=-90, fill="", outline=colors["mouth"], width=2)
        c.create_arc(x_pos(75), 85 + bounce_y, x_pos(85), 95 + bounce_y, 
                    start=90, extent=90, fill="", outline=colors["mouth"], width=2)
        
        # 胡须
        for i, offset in enumerate([0, 3, 6]):
            c.create_line(x_pos(45), 83 + bounce_y + offset, x_pos(20), 78 + bounce_y + offset - 5, 
                         fill=colors["whiskers"], width=1)
            c.create_line(x_pos(105), 83 + bounce_y + offset, x_pos(130), 78 + bounce_y + offset - 5, 
                         fill=colors["whiskers"], width=1)
        
        # 移动时的尘土效果
        if self.state == "walking" and abs(leg_offset) > 4:
            for i in range(3):
                dust_x = x_pos(70) + random.randint(-30, 30)
                dust_y = 145 + bounce_y + random.randint(0, 10)
                c.create_text(dust_x, dust_y, text="·", fill="#999999", font=("Arial", 8))
        
    def create_menu(self):
        """创建右键菜单"""
        self.menu = tk.Menu(self.root, tearoff=0, font=("微软雅黑", 10))
        self.menu.add_command(label="🎤 和我说话", command=self.talk)
        self.menu.add_command(label="🤚 摸摸头", command=self.pet_head)
        self.menu.add_command(label="🍖 喂食", command=self.feed)
        self.menu.add_command(label="💕 撸猫", command=self.love_pet)
        self.menu.add_command(label="🏃 让我跑", command=self.start_running)
        self.menu.add_command(label="🧎 让我休息", command=self.start_resting)
        self.menu.add_separator()
        self.menu.add_command(label="❌ 退出", command=self.quit_pet)
        
    def play_sound(self, sound_type):
        """播放音效"""
        def _play():
            try:
                import winsound
                if sound_type == "meow":
                    winsound.Beep(800, 100)
                    winsound.Beep(1000, 150)
                    winsound.Beep(600, 200)
                elif sound_type == "purr":
                    for _ in range(3):
                        winsound.Beep(200, 100)
                        winsound.Beep(150, 100)
                elif sound_type == "happy":
                    winsound.Beep(600, 100)
                    winsound.Beep(800, 100)
                    winsound.Beep(1000, 100)
                    winsound.Beep(1200, 150)
                elif sound_type == "eat":
                    for _ in range(4):
                        winsound.Beep(400, 50)
                        winsound.Beep(500, 50)
                elif sound_type == "hello":
                    winsound.Beep(500, 150)
                    winsound.Beep(700, 150)
                    winsound.Beep(900, 200)
                elif sound_type == "run":
                    for _ in range(2):
                        winsound.Beep(300, 50)
                        winsound.Beep(400, 50)
            except:
                pass
        threading.Thread(target=_play, daemon=True).start()
        
    def animate(self):
        """动画循环"""
        # 尾巴摇摆
        self.tail_angle += 0.12
        
        # 耳朵摆动
        self.ear_wiggle += 0.08
        
        # 腿部动画（移动时）
        if self.state == "walking":
            self.leg_phase += 0.3
        
        # 随机眨眼
        if random.random() < 0.02:
            self.blink = True
            self.root.after(150, lambda: setattr(self, 'blink', False))
        
        # 弹跳效果
        if self.state == "walking":
            self.bounce = abs(math.sin(self.leg_phase)) * 3
        else:
            self.bounce = math.sin(self.tail_angle * 2) * 1
        
        self.draw_pet()
        self.root.after(40, self.animate)
        
    def auto_move(self):
        """自动移动"""
        if self.dragging:
            self.root.after(50, self.auto_move)
            return
            
        current_time = datetime.now().timestamp()
        
        # 检查是否在暂停中
        if current_time < self.pause_until:
            self.root.after(50, self.auto_move)
            return
            
        if self.state == "walking":
            # 移动
            if self.direction == "right":
                self.x += self.speed
                if self.x > self.screen_width - 160:
                    self.direction = "left"
            else:
                self.x -= self.speed
                if self.x < 10:
                    self.direction = "right"
                    
            # 更新位置
            self.root.geometry(f"+{int(self.x)}+{int(self.y)}")
            
            # 随机暂停
            if random.random() < 0.005:
                self.state = "sitting"
                self.pause_until = current_time + random.randint(3, 8)
                self.show_bubble(random.choice(["休息一下～", "喵～", "好累呀", "看看风景～"]))
                self.root.after(int((self.pause_until - current_time) * 1000), self.resume_walking)
                
        self.root.after(50, self.auto_move)
        
    def resume_walking(self):
        """恢复走动"""
        self.state = "walking"
        self.direction = random.choice(["left", "right"])
        
    def start_running(self):
        """开始跑步"""
        self.play_sound("run")
        self.speed = 5
        self.state = "walking"
        self.show_bubble("跑起来！嗖嗖嗖～")
        self.root.after(5000, lambda: setattr(self, 'speed', 2))
        
    def start_resting(self):
        """开始休息"""
        self.state = "sitting"
        self.play_sound("purr")
        self.show_bubble("好的，我休息一下～呼噜呼噜...")
        
    def random_behavior(self):
        """随机行为"""
        if random.random() < 0.05:
            behaviors = [
                (self.start_running, "我要跑起来啦！"),
                (self.ear_twitch, None),
                (self.tail_wag, "开心～"),
                (self.look_around, "这里有什么？"),
            ]
            behavior = random.choice(behaviors)
            if behavior[1]:
                self.show_bubble(behavior[1])
            behavior[0]()
        self.root.after(5000, self.random_behavior)
        
    def ear_twitch(self):
        """耳朵抽动"""
        self.ear_wiggle += 2
        
    def tail_wag(self):
        """摇尾巴"""
        self.tail_angle += 3
        
    def look_around(self):
        """四处张望"""
        original_dir = self.direction
        self.direction = "left"
        self.root.after(1000, lambda: setattr(self, 'direction', 'right'))
        self.root.after(2000, lambda: setattr(self, 'direction', original_dir))
        
    def show_menu(self, event):
        """显示右键菜单"""
        self.menu.post(event.x_root, event.y_root)
        
    def on_click(self, event):
        """鼠标按下"""
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y
        
    def on_drag(self, event):
        """拖动宠物"""
        self.dragging = True
        self.state = "sitting"
        x = self.root.winfo_x() + (event.x - self.drag_data["x"])
        y = self.root.winfo_y() + (event.y - self.drag_data["y"])
        self.x = x
        self.y = y
        self.root.geometry(f"+{int(x)}+{int(y)}")
        
    def on_release(self, event):
        """鼠标释放"""
        self.dragging = False
        self.play_sound("meow")
        self.root.after(2000, self.resume_walking)
        
    def on_double_click(self, event):
        """双击 - 显示爱心"""
        self.play_sound("happy")
        self.show_bubble("最喜欢主人了！❤️")
        self.show_hearts()
        
    def show_hearts(self):
        """显示爱心动画"""
        hearts = ["❤️", "💖", "💕", "💗", "💝"]
        for i in range(5):
            x = random.randint(30, 130)
            heart = self.canvas.create_text(x, 45, text=random.choice(hearts), 
                                           font=("Segoe UI Emoji", 14))
            self.animate_heart(heart, 0)
            
    def animate_heart(self, heart_id, step):
        """爱心上升动画"""
        if step < 25:
            self.canvas.move(heart_id, random.randint(-2, 2), -3)
            self.canvas.after(50, lambda: self.animate_heart(heart_id, step + 1))
        else:
            self.canvas.delete(heart_id)
        
    def talk(self):
        """随机说话"""
        self.play_sound("hello")
        
        hour = datetime.now().hour
        if 5 <= hour < 11:
            time_period = "morning"
        elif 11 <= hour < 14:
            time_period = "noon"
        elif 14 <= hour < 18:
            time_period = "afternoon"
        elif 18 <= hour < 22:
            time_period = "evening"
        else:
            time_period = "night"
            
        if random.random() < 0.3:
            message = random.choice(self.time_talks[time_period])
        else:
            message = random.choice(self.greetings + self.random_talks)
            
        self.show_bubble(message)
        
    def show_bubble(self, message):
        """显示对话气泡"""
        self.bubble_label.configure(text=message)
        self.bubble_frame.pack(before=self.canvas, pady=(0, 5))
        
        self.root.after(3500, self.hide_bubble)
        
    def hide_bubble(self):
        """隐藏对话气泡"""
        self.bubble_frame.pack_forget()
        
    def pet_head(self):
        """摸摸头"""
        self.play_sound("purr")
        reactions = [
            "喵～好舒服～",
            "再摸摸～",
            "呼噜呼噜...",
            "最喜欢主人摸我了！",
            "嘿嘿～好痒～"
        ]
        self.show_bubble(random.choice(reactions))
        
    def feed(self):
        """喂食"""
        self.play_sound("eat")
        reactions = [
            "好好吃！谢谢主人！",
            "吃饱了～好满足！",
            "这是什么？好好吃！",
            "还要还要！",
            "嗝～吃饱了"
        ]
        self.show_bubble(random.choice(reactions))
        
    def love_pet(self):
        """撸猫"""
        self.play_sound("happy")
        self.show_hearts()
        reactions = [
            "呼噜呼噜～好幸福～",
            "再用力点～",
            "喵呜～",
            "好舒服呀～",
            "爱你哟～"
        ]
        self.show_bubble(random.choice(reactions))
        
    def auto_talk(self):
        """自动说话（每30-60秒）"""
        if random.random() < 0.3:
            self.talk()
        self.root.after(random.randint(30000, 60000), self.auto_talk)
        
    def quit_pet(self):
        """退出宠物"""
        self.play_sound("meow")
        self.show_bubble("主人再见！我会想你的！")
        self.root.after(1500, self.root.destroy)
        
    def run(self):
        """运行宠物"""
        self.play_sound("hello")
        self.show_bubble("喵～你好呀！我是你的彩色小猫咪～")
        self.root.mainloop()

if __name__ == "__main__":
    pet = DesktopPet()
    pet.run()
