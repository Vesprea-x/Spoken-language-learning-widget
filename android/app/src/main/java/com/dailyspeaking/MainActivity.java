package com.dailyspeaking;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.graphics.Color;
import android.graphics.Typeface;
import android.view.Gravity;
import android.view.View;
import android.widget.*;
import android.speech.tts.TextToSpeech;
import org.json.JSONObject;
import java.util.Locale;
import java.util.List;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.Set;

public class MainActivity extends Activity {
    static final int PAPER = 0xfff8f4e9, INK = 0xff303735, TEAL = 0xff668985;
    TextToSpeech speech;
    boolean ready;
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(PAPER);
        getWindow().setNavigationBarColor(PAPER);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        speech = new TextToSpeech(this, status -> ready = status == TextToSpeech.SUCCESS);
        show();
    }
    int dp(int value) { return Math.round(value * getResources().getDisplayMetrics().density); }
    android.graphics.drawable.GradientDrawable round(int color, int radius) {
        android.graphics.drawable.GradientDrawable d = new android.graphics.drawable.GradientDrawable();
        d.setColor(color); d.setCornerRadius(dp(radius)); return d;
    }
    TextView label(String s, int size, int color) {
        TextView t = new TextView(this); t.setText(s); t.setTextSize(size); t.setTextColor(color);
        t.setGravity(Gravity.CENTER); return t;
    }
    void show() {
        JSONObject phrase = SpeakingWidget.current(this);
        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(dp(20), dp(16), dp(20), dp(24));
        page.setBackgroundColor(PAPER);
        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        TextView menu = label("☰", 26, TEAL);
        menu.setContentDescription("语言和类别");
        menu.setOnClickListener(v -> settings(v));
        top.addView(menu, dp(48), dp(48));
        top.addView(new View(this), new LinearLayout.LayoutParams(0, 1, 1));
        ImageButton speaker = new ImageButton(this);
        speaker.setImageResource(R.drawable.ic_speaker);
        speaker.setBackgroundColor(Color.TRANSPARENT);
        speaker.setContentDescription("朗读");
        speaker.setEnabled(phrase != null);
        speaker.setOnClickListener(v -> speak(phrase));
        top.addView(speaker, dp(48), dp(48));
        page.addView(top);
        LinearLayout center = new LinearLayout(this);
        center.setOrientation(LinearLayout.VERTICAL);
        center.setGravity(Gravity.CENTER);
        center.setPadding(dp(8), 0, dp(8), 0);
        TextView foreign = label(phrase == null ? "✓" : phrase.optString("text"), 28, INK);
        foreign.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
        center.addView(foreign, -1, -2);
        TextView translation = label(phrase == null ? "当前分类已全部熟悉" : phrase.optString("translation"), 19, TEAL);
        translation.setPadding(0, dp(18), 0, 0);
        center.addView(translation, -1, -2);
        page.addView(center, new LinearLayout.LayoutParams(-1, 0, 1));
        LinearLayout choices = new LinearLayout(this);
        choices.setPadding(dp(4), dp(4), dp(4), dp(4));
        choices.setBackground(round(0xffdce6df, 18));
        TextView unfamiliar = label("不熟悉", 16, Color.WHITE);
        unfamiliar.setBackground(round(TEAL, 14));
        choices.addView(unfamiliar, new LinearLayout.LayoutParams(0, dp(48), 1));
        TextView familiar = label("熟悉", 16, INK);
        familiar.setOnClickListener(v -> {
            if (phrase != null) {
                Set<String> known = new HashSet<>(getSharedPreferences("study", 0).getStringSet("known", new HashSet<>()));
                known.add(phrase.optString("id"));
                getSharedPreferences("study", 0).edit().putStringSet("known", known).apply();
                SpeakingWidget.refresh(this); show();
            }
        });
        choices.addView(familiar, new LinearLayout.LayoutParams(0, dp(48), 1));
        if (phrase != null) page.addView(choices, -1, -2);
        else {
            Button reset = new Button(this); reset.setText("重置熟悉记录");
            reset.setOnClickListener(v -> resetKnown()); page.addView(reset);
        }
        setContentView(page);
    }
    void speak(JSONObject phrase) {
        if (phrase == null) return;
        if (ready && speech.setLanguage(Locale.forLanguageTag(phrase.optString("language"))) >= 0)
            speech.speak(phrase.optString("text"), TextToSpeech.QUEUE_FLUSH, null, "phrase");
        else Toast.makeText(this, "该语言语音暂不可用", Toast.LENGTH_SHORT).show();
    }
    String languageName(String code) {
        switch (code) {
            case "en": return "英语";
            case "ja": return "日语";
            case "ko": return "韩语";
            case "es": return "西班牙语";
            default: return code;
        }
    }
    void settings(View anchor) {
        PopupMenu popup = new PopupMenu(this, anchor);
        popup.getMenu().add("切换语言");
        popup.getMenu().add("语言类别");
        popup.getMenu().add("组件字体颜色");
        popup.getMenu().add("组件字体大小");
        popup.getMenu().add("组件背景");
        popup.getMenu().add("组件装饰");
        popup.getMenu().add("语料来源");
        boolean locked = getSharedPreferences("study", 0).getBoolean("widgetLocked", false);
        popup.getMenu().add(locked ? "解锁桌面组件" : "锁定桌面组件");
        popup.getMenu().add("重置熟悉记录");
        popup.setOnMenuItemClickListener(item -> {
            String title = item.getTitle().toString();
            if (title.equals("切换语言")) chooseLanguage();
            else if (title.equals("语言类别")) chooseCategory();
            else if (title.equals("组件字体颜色")) chooseColor();
            else if (title.equals("组件字体大小")) chooseSize();
            else if (title.equals("组件背景")) chooseBackground();
            else if (title.equals("组件装饰")) chooseDecoration();
            else if (title.equals("语料来源")) showSource();
            else if (title.equals("锁定桌面组件") || title.equals("解锁桌面组件")) toggleLock(locked);
            else resetKnown();
            return true;
        });
        popup.show();
    }
    void showSource() {
        JSONObject p = SpeakingWidget.current(this);
        String message = "句子来自 Tatoeba，采用 CC BY 2.0 FR 许可。\nhttps://tatoeba.org\nhttps://creativecommons.org/licenses/by/2.0/fr/";
        if (p != null && p.has("sourceId")) {
            message += "\n\n原文 · " + p.optString("author") + "\nhttps://tatoeba.org/en/sentences/show/" + p.optString("sourceId");
            message += "\n\n翻译 · " + p.optString("translationAuthor") + "\nhttps://tatoeba.org/en/sentences/show/" + p.optString("translationId");
            if (!p.isNull("translationViaEnglishId")) message += "\n中文通过英文关联匹配。";
        }
        TextView content = new TextView(this);
        content.setText(message);
        content.setAutoLinkMask(android.text.util.Linkify.WEB_URLS);
        content.setTextIsSelectable(true);
        content.setPadding(dp(20), dp(12), dp(20), dp(12));
        new AlertDialog.Builder(this).setTitle("语料来源").setView(content).setPositiveButton("关闭", null).show();
    }
    void toggleLock(boolean locked) {
        getSharedPreferences("study", 0).edit().putBoolean("widgetLocked", !locked).remove("locked").apply();
        changed();
    }
    void chooseColor() {
        String[] names = {"深灰", "黑色", "白色", "灰色", "蓝色", "绿色", "烟青色", "橙色", "紫色"};
        int[] colors = {INK, 0xff000000, 0xffffffff, 0xff808080, 0xff3976c2,
            0xff408060, 0xff668985, 0xffd1873a, 0xff8856a6};
        new AlertDialog.Builder(this).setTitle("组件字体颜色").setItems(names, (d, i) -> {
            getSharedPreferences("study", 0).edit().putInt("fontColor", colors[i]).apply();
            changed();
        }).show();
    }
    void chooseSize() {
        int[] sizes = {12, 14, 16, 18, 20, 22, 24, 26, 28};
        String[] labels = new String[sizes.length];
        for (int i = 0; i < sizes.length; i++) labels[i] = sizes[i] + " sp";
        new AlertDialog.Builder(this).setTitle("组件字体大小").setItems(labels, (d, i) -> {
            getSharedPreferences("study", 0).edit().putInt("widgetSize", sizes[i]).apply();
            changed();
        }).show();
    }
    void chooseBackground() {
        String[] names = {"透明", "米白", "白色", "黑色", "深灰", "灰色", "烟青色", "蓝色", "绿色", "橙色", "紫色"};
        int[] colors = {0x00000000, 0xfff8f4e9, 0xffffffff, 0xff000000, INK, 0xff808080,
            TEAL, 0xff3976c2, 0xff408060, 0xffd1873a, 0xff8856a6};
        new AlertDialog.Builder(this).setTitle("组件背景").setItems(names, (d, i) -> {
            getSharedPreferences("study", 0).edit().putInt("widgetBackground", colors[i]).apply();
            changed();
        }).show();
    }
    void chooseDecoration() {
        String[] names = {"无装饰", "月亮", "花朵", "太阳", "藤蔓"};
        String[] values = {"none", "moon", "flower", "sun", "vine"};
        new AlertDialog.Builder(this).setTitle("组件装饰")
            .setMessage("透明背景会自动隐藏装饰。")
            .setItems(names, (d, i) -> {
                getSharedPreferences("study", 0).edit().putString("widgetDecoration", values[i]).apply();
                changed();
            }).show();
    }
    void chooseLanguage() {
        List<String> codes = SpeakingWidget.languages(this);
        String[] names = new String[codes.size()];
        for (int i = 0; i < codes.size(); i++) names[i] = languageName(codes.get(i));
        new AlertDialog.Builder(this).setTitle("切换语言").setItems(names, (d, i) -> {
            getSharedPreferences("study", 0).edit().putString("language", codes.get(i)).apply();
            changed();
        }).show();
    }
    void chooseCategory() {
        List<String> categories = new ArrayList<>();
        categories.add("全部"); categories.addAll(SpeakingWidget.categories(this));
        new AlertDialog.Builder(this).setTitle("语言类别").setItems(categories.toArray(new String[0]), (d, i) -> {
            getSharedPreferences("study", 0).edit().putString("category", categories.get(i)).apply();
            changed();
        }).show();
    }
    void resetKnown() {
        new AlertDialog.Builder(this).setMessage("恢复所有已标记熟悉的句子？")
            .setNegativeButton("取消", null).setPositiveButton("重置", (d, i) -> {
                getSharedPreferences("study", 0).edit().remove("known").apply(); changed();
            }).show();
    }
    void changed() { SpeakingWidget.refresh(this); show(); }
    @Override protected void onResume() { super.onResume(); if (speech != null) show(); SpeakingWidget.refresh(this); }
    @Override protected void onDestroy() { if (speech != null) speech.shutdown(); super.onDestroy(); }
}
