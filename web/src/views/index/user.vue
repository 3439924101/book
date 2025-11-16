<template>
  <div class="user">

    <Header />

    <div class="user-content">
      <div class="user-content-left">
        <MineInfosView />
      </div>
      <div class="user-content-right">
        <router-view />
      </div>
    </div>

    <Footer />

  </div>
</template>
<script>
import Header from '@/views/index/components/header'
import Footer from '@/views/index/components/footer'
import MineInfosView from '@/views/index/user/mine-infos-view'

export default {
  components: {
    MineInfosView,
    Footer,
    Header
  },
  data () {
    return {
      collapsed: false
    }
  }
}
</script>
<style scoped lang="less">

.user {
  display: block;
}

.user-content {
  display: flex;
  flex-direction: row;
  max-width: 1180px;
  min-width: 860px;
  margin: 88px auto 40px;
  gap: 32px;

  .user-content-left {
  }

  .user-content-right{
    flex: 1;
    padding-right: 12px;
  }
}
</style>
