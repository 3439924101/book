<template>
  <div class="content">
    <div class="content-left">
      <div class="left-search-item">
        <h4>浏览分类</h4>
        <a-tree 
          :tree-data="cData" 
          :selected-keys="selectedKeys" 
          :expanded-keys="expandedKeys"
          @select="onSelect" 
          @expand="onExpand"
          style="min-height: 220px;">
        </a-tree>
      </div>
      <!--      <div class="left-search-item"><h4>书籍状态</h4>-->
      <!--        <div class="check-item flex-view"><input type="checkbox" name="state"-->
      <!--                                                 id="state0" value=""><label-->
      <!--          for="state0">上架</label>-->
      <!--        </div>-->
      <!--        <div class="check-item flex-view"><input type="checkbox" name="state"-->
      <!--                                                 id="state1" value=""><label-->
      <!--          for="state1">下架</label>-->
      <!--        </div>-->
      <!--        <div class="check-item flex-view"><input type="checkbox" name="state"-->
      <!--                                                 id="state2" value=""><label-->
      <!--          for="state2">预售</label>-->
      <!--        </div>-->
      <!--      </div>-->
      <div class="left-search-item"><h4>热门标签</h4>
        <div class="tag-view tag-flex-view">
            <span class="tag" :class="{'tag-select': selectTagId===item.id}" v-for="item in tagData" :key="item.id"
                  @click="clickTag(item.id)">{{ item.title }}</span>
        </div>
      </div>
    </div>
    <div class="content-right">
      <div class="top-select-view flex-view">
        <div class="order-view">
          <span class="tab"
                :class="selectTabIndex===index? 'tab-select':''"
                v-for="(item,index) in tabData"
                :key="index"
                @click="selectTab(index)">
            {{ item }}
          </span>
          <span :style="{left: tabUnderLeft + 'px'}" class="tab-underline"></span>
        </div>
        <div v-if="selectTabIndex === 4" class="price-sort-view">
          <span class="price-sort-tab"
                :class="priceSortOrder === 'asc' ? 'price-sort-select' : ''"
                @click="selectPriceSort('asc')">
            按照价格升序
          </span>
          <span class="price-sort-tab"
                :class="priceSortOrder === 'desc' ? 'price-sort-select' : ''"
                @click="selectPriceSort('desc')">
            按照价格降序
          </span>
        </div>
      </div>
      <a-spin :spinning="loading" style="min-height: 260px;">
        <div class="pc-book-list flex-view">
          <div
            v-for="item in pageData"
            :key="item.id"
            @click="handleDetail(item)"
            class="book-item item-column-3"
          >
            <div class="img-view">
              <img :src="item.cover">
            </div>
            <div class="info-view">
              <h3 class="book-name">{{ item.title }}</h3>
              <p class="authors">{{ item.author }}</p>
              <p class="translators" v-if="item.translator">{{ item.translator }}（译者）</p>
            </div>
          </div>
          <div v-if="pageData.length <= 0 && !loading" class="no-data">暂时没有符合条件的图书</div>
        </div>
      </a-spin>
      <div class="page-view" style="">
        <a-pagination v-model="page" size="small" @change="changePage" :hideOnSinglePage="true"
                      :defaultPageSize="pageSize" :total="total"/>
      </div>

    </div>

    <div style="position: fixed; bottom: 10px; right: 10px">
      <!-- <a-tag color="blue">源码客服微信：Lengqin1024</a-tag> -->
    </div>
  </div>
</template>

<script>
import {listApi as listClassificationList} from '@/api/index/classification'
import {listApi as listTagList} from '@/api/index/tag'
import {listApi as listBookList} from '@/api/index/book'

export default {
  name: 'Content',
  data () {
    return {
      selectX: 0,
      selectTagId: -1,
      cData: [],
      selectedKeys: [],
      expandedKeys: [],  // 展开的节点keys
      tagData: [],
      loading: false,

      tabData: ['最新', '最热', '推荐', '免费', '付费'],
      selectTabIndex: 0,
      tabUnderLeft: 12,
      priceSortOrder: 'asc',  // 'asc' 升序, 'desc' 降序

      bookData: [],
      pageData: [],

      page: 1,
      total: 0,
      pageSize: 12,
    }
  },
  mounted () {
    this.initSider()
    this.getBookList({})
  },
  methods: {
    initSider () {
      listClassificationList().then(res => {
        console.log('分类数据:', JSON.stringify(res.data, null, 2))
        // 确保数据结构正确，包含children字段
        this.cData = res.data.map(item => {
          // 确保children字段存在且是数组
          if (!item.children) {
            item.children = []
          }
          return item
        })
        console.log('处理后的cData:', JSON.stringify(this.cData, null, 2))
        // 默认折叠所有节点（不展开）
        this.expandedKeys = []
      })
      listTagList().then(res => {
        this.tagData = res.data
      })
    },
    getSelectedKey () {
      if (this.selectedKeys.length > 0) {
        return this.selectedKeys[0]
      } else {
        return -1
      }
    },
    onExpand (expandedKeys) {
      // 当用户手动展开/折叠节点时，更新expandedKeys
      this.expandedKeys = expandedKeys
    },
    onSelect (selectedKeys) {
      this.selectedKeys = selectedKeys
      console.log(this.selectedKeys[0])
      this.selectTagId = -1
      
      // 构建查询参数，保持当前的价格筛选和排序
      const data = {}
      if (this.selectTabIndex === 3) {
        // 免费
        data['price_filter'] = 'free'
        data['sort'] = 'recent'
      } else if (this.selectTabIndex === 4) {
        // 付费
        data['price_filter'] = 'paid'
        data['price_sort'] = this.priceSortOrder
      } else if (this.selectTabIndex === 0) {
        data['sort'] = 'recent'
      } else if (this.selectTabIndex === 1) {
        data['sort'] = 'hot'
      } else if (this.selectTabIndex === 2) {
        data['sort'] = 'recommend'
        if (this.$store.state.user.userId) {
          data['userId'] = this.$store.state.user.userId
        }
      }
      
      if (this.selectedKeys.length > 0) {
        data['c'] = this.getSelectedKey()
      }
      this.getBookList(data)
    },
    clickTag (index) {
      this.selectedKeys = []
      this.selectTagId = index
      
      // 构建查询参数，保持当前的价格筛选和排序
      const data = {tag: this.selectTagId}
      if (this.selectTabIndex === 3) {
        // 免费
        data['price_filter'] = 'free'
        data['sort'] = 'recent'
      } else if (this.selectTabIndex === 4) {
        // 付费
        data['price_filter'] = 'paid'
        data['price_sort'] = this.priceSortOrder
      } else if (this.selectTabIndex === 0) {
        data['sort'] = 'recent'
      } else if (this.selectTabIndex === 1) {
        data['sort'] = 'hot'
      } else if (this.selectTabIndex === 2) {
        data['sort'] = 'recommend'
        if (this.$store.state.user.userId) {
          data['userId'] = this.$store.state.user.userId
        }
      }
      
      this.getBookList(data)
    },
    search () {
      const keyword = this.$refs.keyword.value
      console.log(keyword)
      this.getBookList({'keyword': keyword})
    },
    // clearSearch () {
    //   this.$refs.keyword.value = ''
    //   this.search()
    // },
    // 最新|最热|推荐|免费|付费
    selectTab (index) {
      this.selectTabIndex = index
      this.tabUnderLeft = 12 + 53 * index
      console.log(this.selectTabIndex)
      
      const data = {}
      
      // 处理排序和价格筛选
      if (index === 0) {
        // 最新
        data['sort'] = 'recent'
      } else if (index === 1) {
        // 最热
        data['sort'] = 'hot'
      } else if (index === 2) {
        // 推荐
        data['sort'] = 'recommend'
        // 如果是推荐，传递用户ID（如果已登录）
        if (this.$store.state.user.userId) {
          data['userId'] = this.$store.state.user.userId
        }
      } else if (index === 3) {
        // 免费
        data['sort'] = 'recent'  // 免费默认按最新排序
        data['price_filter'] = 'free'
      } else if (index === 4) {
        // 付费
        data['price_filter'] = 'paid'
        data['price_sort'] = this.priceSortOrder  // 使用当前选择的价格排序方式
      }
      
      // 添加分类或标签筛选（不能同时选择）
      if (this.selectTagId !== -1) {
        data['tag'] = this.selectTagId
      } else {
        data['c'] = this.getSelectedKey()
      }
      
      this.getBookList(data)
    },
    selectPriceSort (order) {
      // 只在"付费"选项下有效
      if (this.selectTabIndex !== 4) {
        return
      }
      this.priceSortOrder = order
      
      // 构建查询参数，保持当前的分类/标签筛选
      const data = {
        price_filter: 'paid',
        price_sort: order
      }
      
      if (this.selectTagId !== -1) {
        data['tag'] = this.selectTagId
      } else {
        data['c'] = this.getSelectedKey()
      }
      
      this.getBookList(data)
    },
    handleDetail (item) {
      // 跳转新页面
      let text = this.$router.resolve({name: 'detail', query: {id: item.id}})
      window.open(text.href, '_blank')
    },
    // 分页事件
    changePage (page) {
      this.page = page
      let start = (this.page - 1) * this.pageSize
      this.pageData = this.bookData.slice(start, start + this.pageSize)
      console.log('第' + this.page + '页')
    },
    getBookList (data) {
      this.loading = true
      listBookList(data).then(res => {
        this.loading = false
        res.data.forEach((item, index) => {
          if (item.cover) {
            item.cover = this.$BASE_URL + item.cover
          }
        })
        console.log(res)
        this.bookData = res.data
        this.total = this.bookData.length
        this.changePage(1)
      }).catch(err => {
        console.log(err)
        this.loading = false
      })
    }
  }
}

</script>

<style scoped lang="less">
.content {
  display: flex;
  flex-direction: row;
  width: 1180px;
  /* 再向右移动一些，让中间书籍区域与左侧卡片拉开距离 */
  margin: 88px 40px 40px 140px;
}

.content-left {
  width: 260px;
  /* 加大右侧外边距，让“浏览分类/热门标签”和中间区域拉开距离 */
  margin-right: 72px;
}

.left-search-item {
  overflow: hidden;
  border-radius: 16px;
  background: #0f172a;
  background-image: radial-gradient(circle at top left, rgba(56, 189, 248, 0.18), transparent 55%),
    radial-gradient(circle at bottom, rgba(96, 165, 250, 0.18), transparent 55%);
  margin-top: 18px;
  padding: 20px 18px 18px;
  box-shadow: 0 20px 40px rgba(15, 23, 42, 0.35);
}

/* 覆盖分类树组件文字颜色，防止在深色背景下发灰看不清 */
.left-search-item /deep/ .ant-tree-node-content-wrapper,
.left-search-item /deep/ .ant-tree-title {
  color: #e5e7eb;
}

.left-search-item /deep/ .ant-tree-node-content-wrapper:hover {
  background: rgba(15, 23, 42, 0.85);
  color: #7dd3fc;
}

/* 展开/折叠图标样式 - 在深色背景下可见 */
.left-search-item /deep/ .ant-tree-switcher {
  color: #e5e7eb !important;
  background: transparent !important;
}

.left-search-item /deep/ .ant-tree-switcher-icon,
.left-search-item /deep/ .ant-tree-switcher .anticon,
.left-search-item /deep/ .ant-tree-switcher-icon svg {
  color: #e5e7eb !important;
  fill: #e5e7eb !important;
  font-size: 12px;
  filter: brightness(1.5); /* 增加亮度，让图标更清晰 */
}

.left-search-item /deep/ .ant-tree-switcher:hover {
  color: #7dd3fc !important;
  background: rgba(56, 189, 248, 0.1) !important;
}

.left-search-item /deep/ .ant-tree-switcher:hover .anticon,
.left-search-item /deep/ .ant-tree-switcher:hover .anticon svg {
  color: #7dd3fc !important;
  fill: #7dd3fc !important;
}

/* 选中节点的样式 */
.left-search-item /deep/ .ant-tree-node-selected .ant-tree-node-content-wrapper {
  background: rgba(56, 189, 248, 0.2) !important;
  color: #7dd3fc !important;
}

.left-search-item /deep/ .ant-tree-node-selected .ant-tree-switcher-icon,
.left-search-item /deep/ .ant-tree-node-selected .ant-tree-switcher .anticon,
.left-search-item /deep/ .ant-tree-node-selected .ant-tree-switcher-icon svg {
  color: #7dd3fc !important;
  fill: #7dd3fc !important;
}

h4 {
  color: #e5e7eb;
  font-weight: 600;
  font-size: 15px;
  line-height: 24px;
  height: 24px;
}

.category-item {
  cursor: pointer;
  color: #e5e7eb;
  margin: 12px 0 0;
  padding-left: 16px;
}

ul {
  margin: 0;
  padding: 0;
}

ul {
  list-style-type: none;
}

li {
  margin: 4px 0 0;
  display: list-item;
  text-align: -webkit-match-parent;
}

.child {
  color: #e5e7eb;
  padding-left: 16px;
}

.child:hover {
  color: #7dd3fc;
}

.select {
  color: #38bdf8;
}

.flex-view {
  -webkit-box-pack: justify;
  -ms-flex-pack: justify;
  //justify-content: space-between;
  display: flex;
}

.name {
  font-size: 14px;
}

.name:hover {
  color: #4684e2;
}

.count {
  font-size: 14px;
  color: #999;
}

.check-item {
  font-size: 0;
  height: 18px;
  line-height: 12px;
  margin: 12px 0 0;
  color: #333;
  cursor: pointer;
  -webkit-box-align: center;
  -ms-flex-align: center;
  align-items: center;
}

.check-item input {
  cursor: pointer;
}

.check-item label {
  font-size: 14px;
  margin-left: 12px;
  cursor: pointer;
  -webkit-box-flex: 1;
  -ms-flex: 1;
  flex: 1;
}

.tag-view {
  -ms-flex-wrap: wrap;
  flex-wrap: wrap;
  margin-top: 4px;
}

.tag-flex-view {
  display: -webkit-box;
  display: -ms-flexbox;
  display: flex;
}

.tag {
  background: #fff;
  border: 1px solid #a1adc6;
  -webkit-box-sizing: border-box;
  box-sizing: border-box;
  border-radius: 16px;
  height: 20px;
  line-height: 18px;
  padding: 0 8px;
  margin: 8px 8px 0 0;
  cursor: pointer;
  font-size: 12px;
  color: #152833;
}

.tag:hover {
  background: #4684e3;
  color: #fff;
  border: 1px solid #4684e3;
}

.tag-select {
  background: #4684e3;
  color: #fff;
  border: 1px solid #4684e3;
}

.content-right {
  -webkit-box-flex: 1;
  -ms-flex: 1;
  flex: 1;
  padding-top: 12px;

  .pc-search-view {
    margin: 0 0 24px;
    -webkit-box-align: center;
    -ms-flex-align: center;
    align-items: center;

    .search-icon {
      width: 20px;
      height: 20px;
      -webkit-box-flex: 0;
      -ms-flex: 0 0 20px;
      flex: 0 0 20px;
      margin-right: 16px;
    }

    input {
      outline: none;
      border: 0px;
      -webkit-box-flex: 1;
      -ms-flex: 1;
      flex: 1;
      border-bottom: 1px solid #cedce4;
      color: #152844;
      font-size: 14px;
      height: 22px;
      line-height: 22px;
      -ms-flex-item-align: end;
      align-self: flex-end;
      padding-bottom: 8px;
    }

    .clear-search-icon {
      position: relative;
      left: -20px;
      cursor: pointer;
    }

    button {
      outline: none;
      border: none;
      font-size: 14px;
      color: #fff;
      background: #288dda;
      border-radius: 32px;
      width: 88px;
      height: 32px;
      line-height: 32px;
      margin-left: 2px;
      cursor: pointer;
    }

    .float-count {
      color: #999;
      margin-left: 24px;
    }
  }

  .flex-view {
    display: flex;
  }

  .top-select-view {
    -webkit-box-pack: justify;
    -ms-flex-pack: justify;
    justify-content: space-between;
    -webkit-box-align: center;
    -ms-flex-align: center;
    align-items: center;
    height: 40px;
    line-height: 40px;
    
    .price-sort-view {
      display: flex;
      gap: 16px;
      
      .price-sort-tab {
        color: #999;
        font-size: 14px;
        cursor: pointer;
        padding: 4px 8px;
        border-radius: 4px;
        transition: all 0.3s;
        
        &:hover {
          color: #4684e2;
          background: #f0f5ff;
        }
        
        &.price-sort-select {
          color: #4684e2;
          font-weight: 600;
          background: #e6f7ff;
        }
      }
    }

    .type-view {
      position: relative;
      font-weight: 400;
      font-size: 18px;
      color: #5f77a6;

      .type-tab {
        margin-right: 32px;
        cursor: pointer;
      }

      .type-tab-select {
        color: #152844;
        font-weight: 600;
        font-size: 20px;
      }

      .tab-underline {
        position: absolute;
        bottom: 0;
        //left: 22px;
        width: 16px;
        height: 4px;
        background: #4684e2;
        -webkit-transition: left .3s;
        transition: left .3s;
      }
    }

    .order-view {
      position: relative;
      color: #6c6c6c;
      font-size: 14px;

      .title {
        margin-right: 8px;
      }

      .tab {
        color: #999;
        margin-right: 20px;
        cursor: pointer;
      }

      .tab-select {
        color: #152844;
      }

      .tab-underline {
        position: absolute;
        bottom: 0;
        left: 84px;
        width: 16px;
        height: 4px;
        background: #4684e2;
        -webkit-transition: left .3s;
        transition: left .3s;
      }
    }

  }

  .pc-book-list {
    -ms-flex-wrap: wrap;
    flex-wrap: wrap;

    .book-item {
      min-width: 255px;
      max-width: 255px;
      position: relative;
      flex: 1;
      margin-right: 20px;
      height: fit-content;
      border-radius: 4px;
      overflow: hidden;
      margin-top: 16px;
      cursor: pointer;

      .img-view {
        background: #eaf1f5;
        font-size: 0;
        text-align: center;
        height: 156px;
        padding: 8px 0;

        img {
          height: 100%;
          display: block;
          margin: 0 auto;
          border-radius: 4px;
          -webkit-box-sizing: border-box;
          box-sizing: border-box;
        }
      }

      .info-view {
        background: #f6f9fb;
        text-align: center;
        height: 108px;
        overflow: hidden;
        padding: 0 16px;

        h3 {
          color: #1c355a;
          font-weight: 500;
          font-size: 16px;
          line-height: 20px;
          overflow: hidden;
          text-overflow: ellipsis;
          display: -webkit-box;
          -webkit-line-clamp: 2;
          -webkit-box-orient: vertical;
          margin: 12px 0 8px;
        }

        .authors {
          color: #6f6f6f;
          font-size: 12px;
          line-height: 14px;
          margin-top: 4px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }

        .translators {
          color: #6f6f6f;
          font-size: 12px;
          line-height: 14px;
          margin-top: 4px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
      }
    }

    .no-data {
      height: 200px;
      line-height: 200px;
      text-align: center;
      width: 100%;
      font-size: 16px;
      color: #152844;
    }
  }

  .page-view {
    width: 100%;
    text-align: center;
    margin-top: 48px;
  }
}

</style>
