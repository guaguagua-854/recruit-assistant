<template>
  <el-container style="min-height: 100vh;">
    <el-aside width="220px" style="background:#001529; padding-top:16px;">
      <div style="padding:16px 20px; color:#fff; font-size:18px; font-weight:500; border-bottom:1px solid #143352; margin-bottom:8px;">
        招聘助手
      </div>
      <el-menu
        :default-active="$route.path"
        router
        background-color="#001529"
        text-color="#ffffffa0"
        active-text-color="#409eff"
        style="border-right:none;"
      >
        <el-menu-item index="/resume">
          <el-icon><Document /></el-icon>
          <span>简历管理</span>
        </el-menu-item>
        <el-menu-item index="/jd">
          <el-icon><Briefcase /></el-icon>
          <span>岗位 JD</span>
        </el-menu-item>
        <el-divider style="border-color:#143352; margin:8px 0;" />
        <el-menu-item index="/matching">
          <el-icon><DataAnalysis /></el-icon>
          <span>人岗匹配评价</span>
        </el-menu-item>
        <el-menu-item index="/interview">
          <el-icon><ChatLineSquare /></el-icon>
          <span>模拟面试题</span>
        </el-menu-item>
        <el-divider style="border-color:#143352; margin:8px 0;" />
        <el-menu-item index="/settings">
          <el-icon><Setting /></el-icon>
          <span>系统设置</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-main style="background:#f5f7fa; padding:24px;">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
</script>

<style>
* { box-sizing: border-box; }
body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
.el-menu-item.is-active { background-color: #0d2340 !important; }
</style>
