# ===== СТЕКЛЯННЫЙ ДИЗАЙН =====
res = 'app/src/main/res/'

def put(path, text):
    open(path, 'w', encoding='utf-8').write(text)

def glass(a, b, radius):
    return f'''<shape xmlns:android="http://schemas.android.com/apk/res/android">
  <gradient android:angle="315" android:startColor="{a}" android:centerColor="#1AFFFFFF" android:endColor="{b}"/>
  <corners android:radius="{radius}dp"/>
  <stroke android:width="1dp" android:color="#73FFFFFF"/>
</shape>'''

put(res + 'drawable/bg.xml', glass('#8CB9A6C8', '#A6302838', 30))
put(res + 'drawable/card.xml', glass('#4DFFFFFF', '#14FFFFFF', 18))

def tv(i, size, extra='', width='wrap_content'):
    return f'<TextView android:id="@+id/{i}" android:layout_width="{width}" android:layout_height="wrap_content" android:textSize="{size}sp" android:textColor="#FFFFFF" {extra}/>'

bold = 'android:textStyle="bold"'
soft = 'android:alpha="0.75"'
condensed = 'android:fontFamily="sans-serif-condensed" android:textStyle="bold"'

put(res + 'layout/widget.xml', f'''<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/root" android:layout_width="match_parent" android:layout_height="match_parent"
    android:orientation="vertical" android:padding="14dp" android:background="@drawable/bg">
  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content">
    <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="3" android:orientation="vertical">
      {tv("title", 11, bold + " " + soft)}
      <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:gravity="center_vertical" android:paddingTop="4dp">
        {tv("icon", 22, 'android:background="@drawable/card" android:padding="7dp"')}
        <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="vertical" android:paddingStart="8dp">
          {tv("subject", 16, condensed + ' android:maxLines="2"')}
          {tv("room", 11, 'android:background="@drawable/card" android:paddingStart="8dp" android:paddingEnd="8dp"')}
        </LinearLayout>
      </LinearLayout>
      {tv("time", 26, condensed)}
      <LinearLayout android:id="@+id/timer_row" android:layout_width="wrap_content" android:layout_height="wrap_content">
        {tv("timer_label", 13, 'android:paddingEnd="4dp"')}
        <Chronometer android:id="@+id/timer" android:layout_width="wrap_content" android:layout_height="wrap_content" android:textColor="#FFFFFF" android:textSize="13sp" android:textStyle="bold"/>
      </LinearLayout>
      {tv("dots", 10)}
    </LinearLayout>
    <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="2" android:layout_marginStart="10dp"
        android:orientation="vertical" android:padding="10dp" android:background="@drawable/card">
      {tv("then", 11, bold + " " + soft)}
      {tv("next", 13, 'android:paddingTop="4dp"')}
    </LinearLayout>
  </LinearLayout>
  {tv("footer", 12, bold + ' android:paddingTop="6dp"', "match_parent")}
  <TextView android:id="@+id/list" android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"
      android:paddingTop="4dp" android:textColor="#E6FFFFFF" android:textSize="12sp"/>
</LinearLayout>''')

info = res + 'xml/widget_info.xml'
x = open(info, encoding='utf-8').read()
x = x.replace('android:minWidth="250dp"', 'android:minWidth="320dp"')
x = x.replace('android:targetCellWidth="4"', 'android:targetCellWidth="5"')
x = x.replace('android:targetCellHeight="2"', 'android:targetCellHeight="3"')
x = x.replace('android:minHeight="110dp"', 'android:minHeight="180dp"')
put(info, x)

put('app/src/main/java/ru/urok/widget/Widget.java', r'''package ru.urok.widget;

import android.app.*;
import android.appwidget.*;
import android.content.*;
import android.graphics.Typeface;
import android.os.SystemClock;
import android.text.*;
import android.text.style.*;
import android.view.View;
import android.widget.RemoteViews;
import java.text.SimpleDateFormat;
import java.util.*;

public class Widget extends AppWidgetProvider {
    @Override public void onReceive(Context c, Intent i) { refresh(c); }

    static String hm(long t) { return new SimpleDateFormat("HH:mm", Locale.US).format(new Date(t)); }

    static String icon(String n) {
        String[][] all = {{"Алгебра", "➗"}, {"Геометрия", "📐"}, {"Русский", "✏️"}, {"Практикум", "✏️"},
                {"Литература", "📖"}, {"Информатика", "💻"}, {"Физика", "⚛️"}, {"Физкультура", "🏃"},
                {"Химия", "🧪"}, {"Биология", "🌿"}, {"География", "🌍"}, {"История", "🏛"},
                {"Обществознание", "👥"}, {"Иностранный", "🗣"}, {"Статистика", "📊"}, {"Музыка", "🎵"},
                {"Изобразительное", "🎨"}, {"Основы", "⛑"}, {"Разговоры", "💬"}};
        for (String[] p : all) if (n.startsWith(p[0])) return p[1];
        return "📚";
    }

    static String room(Store.Lesson l) {
        if (l.distant) return "дистант";
        return l.room.isEmpty() ? "" : "каб. " + l.room.replace("/", " и ").replace("|", "и");
    }

    static void refresh(Context c) {
        long now = System.currentTimeMillis();
        Calendar date = Calendar.getInstance();
        List<Store.Lesson> day = Store.day(c, date);
        int offset = 0;
        while ((day.isEmpty() || now >= day.get(day.size() - 1).end) && offset < 7) {
            date.add(Calendar.DAY_OF_MONTH, 1);
            offset++;
            day = Store.day(c, date);
        }

        String title = "НЕТ РАСПИСАНИЯ", subject = "Жду фотку", footer = "", label = null;
        String then = "ПОТОМ", next = "Поделись фоткой из MAX", time = "";
        long target = 0;
        Store.Lesson shown = null;
        SpannableStringBuilder list = new SpannableStringBuilder();
        SpannableStringBuilder dots = new SpannableStringBuilder();

        if (!day.isEmpty()) {
            Store.Lesson current = null, upcoming = null, first = null, firstReal = null;
            for (Store.Lesson l : day) {
                if (!l.empty) {
                    if (firstReal == null) firstReal = l;
                    if (first == null && !l.distant) first = l;
                    if (upcoming == null && l.start > now) upcoming = l;
                }
                if (now >= l.start && now < l.end) current = l;
            }
            String when = offset == 0 ? "" : offset == 1 ? "ЗАВТРА · "
                    : new SimpleDateFormat("EEEE", new Locale("ru")).format(date.getTime()).toUpperCase() + " · ";
            Store.Lesson after = null;
            if (current != null) {
                shown = current;
                after = upcoming;
                title = "СЕЙЧАС " + current.num + " УРОК";
                label = "До звонка";
                target = current.end;
            } else if (upcoming != null) {
                shown = upcoming;
                boolean before = offset > 0 || now < firstReal.start;
                title = before ? when + "ПЕРВЫЙ УРОК"
                        : upcoming.num == 3 ? "ЗАВТРАК" : upcoming.num == 5 ? "ОБЕД" : "ПЕРЕМЕНА";
                if (offset == 0) { label = "Начнётся через"; target = upcoming.start; }
                for (Store.Lesson l : day)
                    if (after == null && !l.empty && l.num > upcoming.num) after = l;
            }
            if (shown != null) {
                subject = shown.name;
                time = hm(shown.start) + " – " + hm(shown.end);
            }
            next = after == null ? "Это последний урок на сегодня"
                    : after.name + "\n" + room(after) + "\n" + hm(after.start);
            footer = (first == null ? "Весь день дистант"
                    : "Прийти " + (first.num == 2 ? "ко " : "к ") + first.num + " уроку в " + hm(first.start))
                    + " · конец в " + hm(day.get(day.size() - 1).end);
            for (Store.Lesson l : day) {
                int from = list.length();
                String r = room(l);
                list.append(l.num + ". " + l.name + (r.isEmpty() ? "" : "  " + r.replace("каб. ", "(") + (l.distant ? "" : ")")) + "\n");
                if (l == shown) {
                    list.setSpan(new ForegroundColorSpan(0xFFFFC2D4), from, list.length(), 0);
                    list.setSpan(new StyleSpan(Typeface.BOLD), from, list.length(), 0);
                }
                if (l.num == 2 && day.size() > 2) list.append("    🍳 завтрак\n");
                if (l.num == 4 && day.size() > 4) list.append("    🍲 обед\n");
                int dot = dots.length();
                dots.append("● ");
                if (l.end > now && offset == 0 || offset > 0)
                    dots.setSpan(new ForegroundColorSpan(l == shown ? 0xFFFFC2D4 : 0x59FFFFFF), dot, dots.length(), 0);
            }
        }

        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget);
        v.setTextViewText(R.id.title, title);
        v.setTextViewText(R.id.icon, icon(subject));
        v.setTextViewText(R.id.subject, subject);
        v.setTextViewText(R.id.room, shown == null ? "" : room(shown));
        v.setViewVisibility(R.id.room, shown == null || room(shown).isEmpty() ? View.GONE : View.VISIBLE);
        v.setTextViewText(R.id.time, time);
        v.setTextViewText(R.id.dots, dots);
        v.setTextViewText(R.id.then, then);
        v.setTextViewText(R.id.next, next);
        v.setTextViewText(R.id.footer, footer);
        v.setTextViewText(R.id.list, list);
        v.setViewVisibility(R.id.timer_row, label == null ? View.GONE : View.VISIBLE);
        if (label != null) {
            v.setTextViewText(R.id.timer_label, label);
            v.setChronometerCountDown(R.id.timer, true);
            v.setChronometer(R.id.timer, SystemClock.elapsedRealtime() + target - now, null, true);
        }
        v.setOnClickPendingIntent(R.id.root, PendingIntent.getActivity(c, 0,
                new Intent(c, MainActivity.class), PendingIntent.FLAG_IMMUTABLE));
        AppWidgetManager.getInstance(c).updateAppWidget(new ComponentName(c, Widget.class), v);
        schedule(c, now);
    }

    private static void schedule(Context c, long now) {
        Calendar m = Calendar.getInstance();
        m.add(Calendar.DAY_OF_MONTH, 1);
        m.set(Calendar.HOUR_OF_DAY, 0);
        m.set(Calendar.MINUTE, 0);
        m.set(Calendar.SECOND, 1);
        long wake = m.getTimeInMillis();
        for (Store.Lesson l : Store.day(c, Calendar.getInstance())) {
            if (l.start > now) wake = Math.min(wake, l.start);
            if (l.end > now) wake = Math.min(wake, l.end);
        }
        AlarmManager am = c.getSystemService(AlarmManager.class);
        PendingIntent pi = PendingIntent.getBroadcast(c, 1, new Intent(c, Widget.class),
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        try { am.setExactAndAllowWhileIdle(AlarmManager.RTC, wake + 500, pi); }
        catch (SecurityException e) { am.set(AlarmManager.RTC, wake + 500, pi); }
    }
}
''')
# ===== МИНИМАЛИЗМ =====
res = 'app/src/main/res/'

def put(path, text):
    open(path, 'w', encoding='utf-8').write(text)

def glass(a, b, radius, line):
    return f'''<shape xmlns:android="http://schemas.android.com/apk/res/android">
  <gradient android:angle="315" android:startColor="{a}" android:endColor="{b}"/>
  <corners android:radius="{radius}dp"/>
  <stroke android:width="1dp" android:color="{line}"/>
</shape>'''

put(res + 'drawable/bg.xml', glass('#80A7A1B0', '#99403A48', 30, '#80FFFFFF'))
put(res + 'drawable/card.xml', glass('#2EFFFFFF', '#14FFFFFF', 18, '#33FFFFFF'))
put(res + 'drawable/book.xml', '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:fillColor="#FFFFFF" android:pathData="M2,5C5,3.5 9,3.5 11,5.5L11,20C9,18.5 5,18.5 2,19.5ZM22,5C19,3.5 15,3.5 13,5.5L13,20C15,18.5 19,18.5 22,19.5Z"/>
</vector>''')

def tv(i, size, extra=''):
    return f'<TextView android:id="@+id/{i}" android:layout_width="wrap_content" android:layout_height="wrap_content" android:textSize="{size}sp" android:textColor="#FFFFFF" {extra}/>'

big = 'android:fontFamily="sans-serif-condensed" android:textStyle="bold"'
soft = 'android:alpha="0.7"'

put(res + 'layout/widget.xml', f'''<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/root" android:layout_width="match_parent" android:layout_height="match_parent"
    android:padding="14dp" android:background="@drawable/bg">
  <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="3" android:orientation="vertical" android:gravity="center_vertical">
    {tv("title", 11, 'android:textStyle="bold" ' + soft)}
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:gravity="center_vertical" android:paddingTop="4dp">
      <ImageView android:layout_width="40dp" android:layout_height="40dp" android:padding="8dp" android:background="@drawable/card" android:src="@drawable/book"/>
      <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="vertical" android:paddingStart="8dp">
        {tv("subject", 15, big + ' android:textAllCaps="true" android:maxLines="2"')}
        {tv("room", 11, 'android:background="@drawable/card" android:paddingStart="8dp" android:paddingEnd="8dp"')}
      </LinearLayout>
    </LinearLayout>
    {tv("time", 28, big)}
    <LinearLayout android:id="@+id/timer_row" android:layout_width="wrap_content" android:layout_height="wrap_content">
      {tv("timer_label", 12, 'android:paddingEnd="4dp"')}
      <Chronometer android:id="@+id/timer" android:layout_width="wrap_content" android:layout_height="wrap_content" android:textColor="#FFFFFF" android:textSize="12sp"/>
    </LinearLayout>
    {tv("dots", 10)}
    {tv("footer", 11, soft)}
  </LinearLayout>
  <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="2" android:layout_marginStart="10dp"
      android:orientation="vertical" android:padding="10dp" android:background="@drawable/card">
    {tv("then", 11, 'android:textStyle="bold" ' + soft)}
    {tv("next", 13, 'android:paddingTop="4dp"')}
  </LinearLayout>
</LinearLayout>''')

info = res + 'xml/widget_info.xml'
x = open(info, encoding='utf-8').read()
for a, b in [('minWidth="250dp"', 'minWidth="320dp"'), ('targetCellWidth="4"', 'targetCellWidth="5"')]:
    x = x.replace(a, b)
put(info, x)

put('app/src/main/java/ru/urok/widget/Widget.java', r'''package ru.urok.widget;

import android.app.*;
import android.appwidget.*;
import android.content.*;
import android.os.SystemClock;
import android.text.*;
import android.text.style.*;
import android.view.View;
import android.widget.RemoteViews;
import java.text.SimpleDateFormat;
import java.util.*;

public class Widget extends AppWidgetProvider {
    @Override public void onReceive(Context c, Intent i) { refresh(c); }

    static String hm(long t) { return new SimpleDateFormat("HH:mm", Locale.US).format(new Date(t)); }

    static String room(Store.Lesson l) {
        if (l.distant) return "дистант";
        return l.room.isEmpty() ? "" : "каб. " + l.room.replace("/", " и ").replace("|", "и");
    }

    static void refresh(Context c) {
        long now = System.currentTimeMillis();
        Calendar date = Calendar.getInstance();
        List<Store.Lesson> day = Store.day(c, date);
        int offset = 0;
        while ((day.isEmpty() || now >= day.get(day.size() - 1).end) && offset < 7) {
            date.add(Calendar.DAY_OF_MONTH, 1);
            offset++;
            day = Store.day(c, date);
        }

        String title = "НЕТ РАСПИСАНИЯ", subject = "Жду фотку", time = "", footer = "", label = null;
        String next = "Поделись фоткой из MAX";
        long target = 0;
        Store.Lesson shown = null;
        SpannableStringBuilder dots = new SpannableStringBuilder();

        if (!day.isEmpty()) {
            Store.Lesson current = null, upcoming = null, first = null, firstReal = null, after = null;
            for (Store.Lesson l : day) {
                if (!l.empty) {
                    if (firstReal == null) firstReal = l;
                    if (first == null && !l.distant) first = l;
                    if (upcoming == null && l.start > now) upcoming = l;
                }
                if (now >= l.start && now < l.end) current = l;
            }
            if (current != null) {
                shown = current;
                after = upcoming;
                title = "СЕЙЧАС " + current.num + " УРОК";
                label = "До звонка";
                target = current.end;
            } else if (upcoming != null) {
                shown = upcoming;
                String when = offset == 0 ? "" : offset == 1 ? "ЗАВТРА · "
                        : new SimpleDateFormat("EEEE", new Locale("ru")).format(date.getTime()).toUpperCase() + " · ";
                boolean before = offset > 0 || now < firstReal.start;
                title = before ? when + "СЛЕДУЮЩИЙ УРОК"
                        : upcoming.num == 3 ? "ЗАВТРАК" : upcoming.num == 5 ? "ОБЕД" : "ПЕРЕМЕНА";
                if (offset == 0) { label = "Через"; target = upcoming.start; }
                for (Store.Lesson l : day)
                    if (after == null && !l.empty && l.num > upcoming.num) after = l;
            }
            if (shown != null) {
                subject = shown.name;
                time = hm(shown.start) + " – " + hm(shown.end);
            }
            next = after == null ? "Это последний урок на сегодня"
                    : after.name + "\n" + room(after) + "\n" + hm(after.start);
            footer = (first == null ? "Дистант" : "Прийти " + (first.num == 2 ? "ко " : "к ") + first.num
                    + " уроку, " + hm(first.start)) + " · до " + hm(day.get(day.size() - 1).end);
            for (Store.Lesson l : day) {
                int from = dots.length();
                dots.append("● ");
                boolean done = offset == 0 && l.end <= now;
                if (!done && l != shown)
                    dots.setSpan(new ForegroundColorSpan(0x59FFFFFF), from, dots.length(), 0);
            }
        }

        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget);
        v.setTextViewText(R.id.title, title);
        v.setTextViewText(R.id.subject, subject);
        v.setTextViewText(R.id.room, shown == null ? "" : room(shown));
        v.setViewVisibility(R.id.room, shown == null || room(shown).isEmpty() ? View.GONE : View.VISIBLE);
        v.setTextViewText(R.id.time, time);
        v.setTextViewText(R.id.dots, dots);
        v.setTextViewText(R.id.then, "ПОТОМ");
        v.setTextViewText(R.id.next, next);
        v.setTextViewText(R.id.footer, footer);
        v.setViewVisibility(R.id.timer_row, label == null ? View.GONE : View.VISIBLE);
        if (label != null) {
            v.setTextViewText(R.id.timer_label, label);
            v.setChronometerCountDown(R.id.timer, true);
            v.setChronometer(R.id.timer, SystemClock.elapsedRealtime() + target - now, null, true);
        }
        v.setOnClickPendingIntent(R.id.root, PendingIntent.getActivity(c, 0,
                new Intent(c, MainActivity.class), PendingIntent.FLAG_IMMUTABLE));
        AppWidgetManager.getInstance(c).updateAppWidget(new ComponentName(c, Widget.class), v);
        schedule(c, now);
    }

    private static void schedule(Context c, long now) {
        Calendar m = Calendar.getInstance();
        m.add(Calendar.DAY_OF_MONTH, 1);
        m.set(Calendar.HOUR_OF_DAY, 0);
        m.set(Calendar.MINUTE, 0);
        m.set(Calendar.SECOND, 1);
        long wake = m.getTimeInMillis();
        for (Store.Lesson l : Store.day(c, Calendar.getInstance())) {
            if (l.start > now) wake = Math.min(wake, l.start);
            if (l.end > now) wake = Math.min(wake, l.end);
        }
        AlarmManager am = c.getSystemService(AlarmManager.class);
        PendingIntent pi = PendingIntent.getBroadcast(c, 1, new Intent(c, Widget.class),
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        try { am.setExactAndAllowWhileIdle(AlarmManager.RTC, wake + 500, pi); }
        catch (SecurityException e) { am.set(AlarmManager.RTC, wake + 500, pi); }
    }
}
''')
# ===== СОВМЕЩЁННЫЙ ДИЗАЙН =====
import re

def tv(i, size, extra=''):
    return f'<TextView android:id="@+id/{i}" android:layout_width="wrap_content" android:layout_height="wrap_content" android:textSize="{size}sp" android:textColor="#FFFFFF" android:includeFontPadding="false" {extra}/>'

big = 'android:fontFamily="sans-serif-condensed" android:textStyle="bold"'
soft = 'android:alpha="0.7"'
one = 'android:maxLines="1" android:ellipsize="end"'

put(res + 'layout/widget.xml', f'''<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/root" android:layout_width="match_parent" android:layout_height="match_parent"
    android:padding="9dp" android:background="@drawable/bg">
  <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1" android:orientation="vertical" android:gravity="center_vertical">
    {tv("title", 10, 'android:textStyle="bold" ' + soft)}
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:gravity="center_vertical" android:paddingTop="4dp">
      <ImageView android:layout_width="32dp" android:layout_height="32dp" android:padding="7dp" android:background="@drawable/card" android:src="@drawable/book"/>
      <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="vertical" android:paddingStart="6dp">
        {tv("subject", 14, big + ' android:textAllCaps="true" android:maxLines="2"')}
        {tv("room", 10, 'android:background="@drawable/card" android:paddingStart="7dp" android:paddingEnd="7dp"')}
      </LinearLayout>
    </LinearLayout>
    {tv("time", 22, big + ' android:paddingTop="3dp"')}
    <LinearLayout android:id="@+id/timer_row" android:layout_width="wrap_content" android:layout_height="wrap_content">
      {tv("timer_label", 11, 'android:paddingEnd="4dp"')}
      <Chronometer android:id="@+id/timer" android:layout_width="wrap_content" android:layout_height="wrap_content" android:textColor="#FFFFFF" android:textSize="11sp" android:includeFontPadding="false"/>
    </LinearLayout>
    {tv("dots", 9, 'android:paddingTop="2dp"')}
    {tv("next", 11, one)}
    {tv("footer", 9, soft + ' android:maxLines="2"')}
  </LinearLayout>
  <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1" android:layout_marginStart="8dp"
      android:padding="7dp" android:background="@drawable/card" android:gravity="center_vertical">
    {tv("list", 11, soft.replace("0.7", "0.95"))}
  </LinearLayout>
</LinearLayout>''')

info = res + 'xml/widget_info.xml'
x = open(info, encoding='utf-8').read()
x = re.sub(r'\s*android:minResizeHeight="\d+dp"', '', x)
x = re.sub(r'android:minHeight="\d+dp"', 'android:minHeight="110dp" android:minResizeHeight="100dp"', x)
x = re.sub(r'android:targetCellHeight="\d"', 'android:targetCellHeight="2"', x)
put(info, x)

widget = 'app/src/main/java/ru/urok/widget/Widget.java'
s = open(widget, encoding='utf-8').read()
s = re.sub(r'after\.name \+ .*?hm\(after\.start\)',
           lambda m: '"Далее: " + after.name + (room(after).isEmpty() ? "" : " · " + room(after))', s)
s = s.replace('"Это последний урок на сегодня"', '"Это последний урок"')
s = s.replace('v.setTextViewText(R.id.then, "ПОТОМ");', '''SpannableStringBuilder list = new SpannableStringBuilder();
        for (Store.Lesson l : day) {
            int from = list.length();
            if (from > 0) list.append("\\n");
            String r = l.distant ? "дист" : l.room.replace("/", " и ").replace("|", "и");
            list.append(l.num + ". " + l.name + (r.isEmpty() ? "" : " (" + r + ")"));
            if (l == shown) {
                list.setSpan(new ForegroundColorSpan(0xFFFF9EBB), from, list.length(), 0);
                list.setSpan(new StyleSpan(android.graphics.Typeface.BOLD), from, list.length(), 0);
            }
            String eat = l.num == 2 && day.size() > 2 ? "завтрак" : l.num == 4 && day.size() > 4 ? "обед" : "";
            if (!eat.isEmpty()) {
                int start = list.length();
                list.append("\\n      " + eat);
                list.setSpan(new RelativeSizeSpan(0.8f), start, list.length(), 0);
                list.setSpan(new ForegroundColorSpan(0x99FFFFFF), start, list.length(), 0);
            }
        }
        v.setTextViewText(R.id.list, list);''')
assert 'R.id.list' in s
put(widget, s)
