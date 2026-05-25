import { createRouter, createWebHistory } from 'vue-router'
import NewsList from './views/NewsList.vue'
import SchedulePanel from './views/SchedulePanel.vue'

const routes = [
  { path: '/', component: NewsList },
  { path: '/schedule', component: SchedulePanel },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
