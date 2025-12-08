<template>
  <div class="content-list">
    <div class="list-title">我的心愿单</div>
    <div role="tablist" class="list-tabs-view flex-view">
    </div>
    <div class="cart-actions" v-if="wishData.length > 0">
      <div class="select-all">
        <input type="checkbox" id="selectAll" v-model="selectAll" @change="handleSelectAll">
        <label for="selectAll">全选</label>
      </div>
      <div class="cart-summary">
        <span class="selected-count">已选择 {{selectedBooks.length}} 本</span>
        <span class="total-points">共需积分：<strong>{{totalPoints}}</strong>（{{totalPrice}}元）</span>
        <button class="pay-btn" :disabled="selectedBooks.length === 0 || isPaying" @click="handleBatchBorrow">
          {{isPaying ? '付费中...' : '批量付费'}}
        </button>
      </div>
    </div>
    <div class="list-content">
      <div class="collect-book-view">
        <div class="book-list flex-view">
          <div class="book-item item-column-3" v-for="(item,index) in wishData" :key="index">
            <div class="checkbox-wrapper">
              <input type="checkbox" :id="'book-' + item.id" v-model="selectedBookIds" :value="item.id" @change="updateSelectedBooks">
              <label :for="'book-' + item.id"></label>
            </div>
            <div class="remove" @click="handleRemove(item)">移出</div>
            <div class="img-view" @click="handleClickItem(item)">
              <img :src="item.cover">
            </div>
            <div class="info-view">
              <h3 class="book-name">{{item.title}}</h3>
              <p class="authors" v-if="item.author">{{item.author}}（作者)</p>
              <p class="translators" v-if="item.translator">{{item.translator}}（译者）</p>
              <div class="price-info" v-if="item.price">
                <span class="price-label">价格：</span>
                <span class="price-value">{{item.price}}元</span>
                <span class="points-value">（{{getBookPoints(item.price)}}积分）</span>
              </div>
              <div class="price-info" v-else>
                <span class="price-value free">免费</span>
              </div>
            </div>
          </div>
        </div>
        <div v-if="wishData.length === 0" class="empty-cart">
          <p>心愿单为空</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import {getWishBookListApi, removeWishUserApi} from '@/api/index/book'
import {batchBorrowApi} from '@/api/index/borrow'
import {infoApi} from '@/api/index/user'

export default {
  name: 'WishBookView',
  data () {
    return {
      wishData: [],
      selectedBookIds: [],
      selectedBooks: [],
      isPaying: false,
      userScore: 0
    }
  },
  computed: {
    selectAll: {
      get () {
        return this.wishData.length > 0 && this.selectedBookIds.length === this.wishData.length
      },
      set (value) {
        if (value) {
          this.selectedBookIds = this.wishData.map(item => item.id)
        } else {
          this.selectedBookIds = []
        }
        this.updateSelectedBooks()
      }
    },
    totalPoints () {
      return this.selectedBooks.reduce((sum, book) => {
        return sum + this.getBookPoints(book.price)
      }, 0)
    },
    totalPrice () {
      return this.selectedBooks.reduce((sum, book) => {
        const price = parseFloat(book.price) || 0
        return sum + price
      }, 0).toFixed(2)
    }
  },
  mounted () {
    this.getWishBookList()
    this.getUserInfo()
  },
  methods: {
    getUserInfo () {
      const userId = this.$store.state.user.userId
      if (userId) {
        infoApi({id: userId}).then(res => {
          if (res.data) {
            this.userScore = res.data.score || 0
          }
        }).catch(err => {
          console.log(err)
        })
      }
    },
    getBookPoints (price) {
      if (!price) {
        return 0
      }
      try {
        const priceValue = parseFloat(price) || 0
        return Math.floor(priceValue * 10)  // 价格转积分：1元=10积分
      } catch (e) {
        return 0
      }
    },
    updateSelectedBooks () {
      this.selectedBooks = this.wishData.filter(item => this.selectedBookIds.includes(item.id))
    },
    handleSelectAll () {
      this.updateSelectedBooks()
    },
    handleClickItem (record) {
      let text = this.$router.resolve({name: 'detail', query: {id: record.id}})
      window.open(text.href, '_blank')
    },
    handleRemove (record) {
      let username = this.$store.state.user.username
      removeWishUserApi({username: username, bookId: record.id}).then(res => {
        this.$message.success('移除成功')
        // 从选中列表中移除
        const index = this.selectedBookIds.indexOf(record.id)
        if (index > -1) {
          this.selectedBookIds.splice(index, 1)
          this.updateSelectedBooks()
        }
        this.getWishBookList()
        // 通知左侧边栏更新心愿单数量
        this.$root.$emit('update-wish-count')
      }).catch(err => {
        console.log(err)
      })
    },
    handleBatchBorrow () {
      if (this.selectedBooks.length === 0) {
        this.$message.warn('请选择要付费的图书')
        return
      }

      // 检查积分是否足够
      if (this.userScore < this.totalPoints) {
        this.$message.error(`积分不足，需要 ${this.totalPoints} 积分，当前积分：${this.userScore}`)
        return
      }

      const that = this
      const bookTitles = this.selectedBooks.map(b => b.title).join('、')
      const confirmMsg = `确认付费借阅以下 ${this.selectedBooks.length} 本图书？\n${bookTitles}\n\n共需积分：${this.totalPoints}（${this.totalPrice}元）`
      
      this.$confirm({
        title: '确认批量付费',
        content: confirmMsg,
        onOk () {
          that.isPaying = true
          const bookIds = that.selectedBookIds
          batchBorrowApi({bookIds: bookIds}).then(res => {
            that.$message.success(`成功提交 ${res.data.success_count} 本图书的借阅申请，等待管理员确认`)
            // 清空选中列表
            that.selectedBookIds = []
            that.selectedBooks = []
            // 刷新心愿单和用户积分
            that.getWishBookList()
            that.getUserInfo()
            // 通知左侧边栏更新心愿单数量
            that.$root.$emit('update-wish-count')
            that.isPaying = false
          }).catch(err => {
            that.$message.error(err.msg || '批量付费失败')
            that.isPaying = false
          })
        }
      })
    },
    getWishBookList () {
      let username = this.$store.state.user.username
      getWishBookListApi({username: username}).then(res => {
        res.data.forEach(item => {
          item.cover = this.$BASE_URL + item.cover
        })
        this.wishData = res.data
        // 更新选中列表（移除已不存在的图书）
        this.selectedBookIds = this.selectedBookIds.filter(id => 
          this.wishData.some(book => book.id === id)
        )
        this.updateSelectedBooks()
      }).catch(err => {
        console.log(err.msg)
      })
    }
  }
}
</script>
<style scoped lang="less">
.flex-view {
  display: -webkit-box;
  display: -ms-flexbox;
  display: flex;
}

.content-list {
  -webkit-box-flex: 1;
  -ms-flex: 1;
  flex: 1;

  .list-title {
    color: #152844;
    font-weight: 600;
    font-size: 18px;
    line-height: 24px;
    height: 24px;
    margin-bottom: 4px;
  }

  .list-tabs-view {
    position: relative;
    border-bottom: 1px solid #cedce4;
    height: 12px;
    line-height: 42px;
  }

  .cart-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 0;
    margin-bottom: 16px;
    border-bottom: 1px solid #cedce4;

    .select-all {
      display: flex;
      align-items: center;
      gap: 8px;

      input[type="checkbox"] {
        width: 16px;
        height: 16px;
        cursor: pointer;
      }

      label {
        cursor: pointer;
        color: #152844;
        font-size: 14px;
      }
    }

    .cart-summary {
      display: flex;
      align-items: center;
      gap: 24px;

      .selected-count {
        color: #152844;
        font-size: 14px;
      }

      .total-points {
        color: #152844;
        font-size: 14px;

        strong {
          color: #4684e2;
          font-size: 16px;
        }
      }

      .pay-btn {
        padding: 8px 24px;
        background: #4684e2;
        color: #fff;
        border: none;
        border-radius: 4px;
        font-size: 14px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s;

        &:hover:not(:disabled) {
          background: #3a6fc7;
        }

        &:disabled {
          background: #d9d9d9;
          cursor: not-allowed;
        }
      }
    }
  }

  .empty-cart {
    text-align: center;
    padding: 60px 0;
    color: #999;
    font-size: 16px;
  }
}

.book-list {
  -ms-flex-wrap: wrap;
  flex-wrap: wrap;
  -webkit-box-pack: start;
  -ms-flex-pack: start;
  justify-content: flex-start;

  .book-item {
    position: relative;
    -webkit-box-flex: 1;
    -ms-flex: 1;
    flex: 1;
    margin-right: 20px;
    min-width: 255px;
    max-width: 255px;
    height: fit-content;
    border-radius: 4px;
    overflow: hidden;
    margin-top: 16px;
    cursor: pointer;

    .checkbox-wrapper {
      position: absolute;
      left: 8px;
      top: 8px;
      z-index: 10;

      input[type="checkbox"] {
        width: 18px;
        height: 18px;
        cursor: pointer;
        margin: 0;
      }

      label {
        display: none;
      }
    }

    .remove {
      position: absolute;
      right: 8px;
      top: 8px;
      width: 48px;
      height: 20px;
      text-align: center;
      line-height: 20px;
      color: #fff;
      background: #a1adc5;
      border-radius: 32px;
      cursor: pointer;
      z-index: 5;
    }

    .img-view {
      background: #eaf1f5;
      font-size: 0;
      text-align: center;
      height: 156px;
      padding: 8px 0;

      img {
        max-width: 100%;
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

      .authors, .translators {
        color: #6f6f6f;
        font-size: 12px;
        line-height: 14px;
        margin-top: 4px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .price-info {
        margin-top: 8px;
        font-size: 12px;

        .price-label {
          color: #6f6f6f;
        }

        .price-value {
          color: #4684e2;
          font-weight: 600;

          &.free {
            color: #52c41a;
          }
        }

        .points-value {
          color: #999;
          margin-left: 4px;
        }
      }
    }
  }
}
</style>
