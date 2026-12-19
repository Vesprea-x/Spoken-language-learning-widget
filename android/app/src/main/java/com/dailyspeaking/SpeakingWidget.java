package com.dailyspeaking;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.util.TypedValue;
import android.view.View;
import android.content.Intent;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.util.HashSet;
import java.util.Set;

public class SpeakingWidget extends AppWidgetProvider {
    private static volatile JSONArray cached;
    static synchronized JSONArray phrases(Context c) {
        if (cached != null) return cached;
        try (InputStream in = c.getAssets().open("phrases.json")) {
            java.util.Scanner scanner = new java.util.Scanner(in, StandardCharsets.UTF_8.name()).useDelimiter("\\A");
            cached = new JSONArray(scanner.hasNext() ? scanner.next() : "[]");
            return cached;
        } catch (Exception e) { throw new IllegalStateException(e); }
    }
    static java.util.List<String> languages(Context c) {
        java.util.LinkedHashSet<String> languages = new java.util.LinkedHashSet<>();
        JSONArray all = phrases(c);
        for (int i = 0; i < all.length(); i++) languages.add(all.optJSONObject(i).optString("language"));
        return new java.util.ArrayList<>(languages);
    }
    static java.util.List<String> categories(Context c) {
        java.util.LinkedHashSet<String> categories = new java.util.LinkedHashSet<>();
        JSONArray all = phrases(c);
        for (int i = 0; i < all.length(); i++) categories.add(all.optJSONObject(i).optString("category"));
        return new java.util.ArrayList<>(categories);
    }
    static JSONObject current(Context c) {
        JSONArray all = phrases(c);
        String language = c.getSharedPreferences("study", 0).getString("language", "en");
        String category = c.getSharedPreferences("study", 0).getString("category", "全部");
        JSONArray list = new JSONArray();
        for (int i = 0; i < all.length(); i++)
            if (language.equals(all.optJSONObject(i).optString("language")) &&
                (category.equals("全部") || category.equals(all.optJSONObject(i).optString("category"))))
                list.put(all.optJSONObject(i));
        if (list.length() == 0) return null;
        Set<String> known = c.getSharedPreferences("study", 0).getStringSet("known", new HashSet<>());
        int start = Math.floorMod(LocalDate.now().toEpochDay(), list.length());
        for (int i = 0; i < list.length(); i++) {
            JSONObject p = list.optJSONObject((start + i) % list.length());
            if (!known.contains(p.optString("id"))) return p;
        }
        return null;
    }
    static int backgroundResource(int color) {
        switch (color) {
            case 0xfff8f4e9: return R.drawable.bg_cream;
            case 0xffffffff: return R.drawable.bg_white;
            case 0xff000000: return R.drawable.bg_black;
            case 0xff303735: return R.drawable.bg_dark;
            case 0xff808080: return R.drawable.bg_gray;
            case 0xff668985: return R.drawable.bg_teal;
            case 0xff3976c2: return R.drawable.bg_blue;
            case 0xff408060: return R.drawable.bg_green;
            case 0xffd1873a: return R.drawable.bg_orange;
            case 0xff8856a6: return R.drawable.bg_purple;
            default: return 0;
        }
    }
    static int decorationResource(String name) {
        switch (name) {
            case "moon": return R.drawable.decor_moon;
            case "sun": return R.drawable.decor_sun;
            case "vine": return R.drawable.decor_vine;
            case "flower": return R.drawable.decor_flower;
            default: return 0;
        }
    }
    static void render(Context c, AppWidgetManager manager, int id) {
        JSONObject p = current(c);
        android.content.SharedPreferences prefs = c.getSharedPreferences("study", 0);
        boolean locked = prefs.getBoolean("widgetLocked", false);
        RemoteViews views = new RemoteViews(c.getPackageName(), locked ? R.layout.widget_text : R.layout.widget_open);
        views.setTextViewText(R.id.english, p == null ? "" : p.optString("text"));
        views.setTextViewText(R.id.chinese, p == null ? "" : p.optString("translation"));
        int color = prefs.getInt("fontColor", 0xff303735);
        int background = backgroundResource(prefs.getInt("widgetBackground", 0));
        int decoration = decorationResource(prefs.getString("widgetDecoration", "flower"));
        views.setInt(R.id.root, "setBackgroundResource", background);
        int decorVisibility = background != 0 && decoration != 0 ? View.VISIBLE : View.GONE;
        views.setViewVisibility(R.id.decor_start, decorVisibility);
        views.setViewVisibility(R.id.decor_end, decorVisibility);
        if (decorVisibility == View.VISIBLE) {
            views.setImageViewResource(R.id.decor_start, decoration);
            views.setImageViewResource(R.id.decor_end, decoration);
        }
        views.setTextColor(R.id.english, color);
        views.setTextColor(R.id.chinese, color);
        float size = prefs.getInt("widgetSize", 16);
        views.setTextViewTextSize(R.id.english, TypedValue.COMPLEX_UNIT_SP, size);
        views.setTextViewTextSize(R.id.chinese, TypedValue.COMPLEX_UNIT_SP, size * 0.82f);
        if (!locked) {
            Intent open = new Intent(c, MainActivity.class);
            views.setOnClickPendingIntent(R.id.root, PendingIntent.getActivity(c, id, open,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        }
        manager.updateAppWidget(id, views);
    }
    static void refresh(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        for (int id : m.getAppWidgetIds(new android.content.ComponentName(c, SpeakingWidget.class))) render(c, m, id);
    }
    @Override public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        for (int id : ids) render(c, m, id);
    }
}
