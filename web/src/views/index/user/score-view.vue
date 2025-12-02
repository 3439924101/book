<template>
  <div class="content-list">
    <div class="list-title">我的积分</div>
    <div class="my-score-view">
      <div class="score-title">积分余额：{{score}}</div>
      
      <div class="recharge-section">
        <div class="section-title">充值</div>
        <div class="amount-buttons">
          <div 
            v-for="amount in presetAmounts" 
            :key="amount"
            class="amount-btn"
            :class="{ active: selectedAmount === amount }"
            @click="selectAmount(amount)"
          >
            {{amount}}元
          </div>
          <div 
            class="amount-btn custom"
            :class="{ active: isCustomAmount }"
            @click="selectCustomAmount"
          >
            自定义
          </div>
        </div>
        
        <div v-if="isCustomAmount" class="custom-input">
          <input 
            type="number" 
            v-model="customAmount" 
            placeholder="请输入充值金额"
            min="0.01"
            max="10000"
            step="0.01"
            @input="onCustomAmountInput"
          />
          <span class="unit">元</span>
        </div>
        
        <div v-if="currentAmount > 0" class="points-preview">
          <div class="preview-text">将获得：<span class="points-value">{{pointsToGet}}</span> 积分</div>
          <div class="preview-note">（1元 = 10积分）</div>
        </div>
        
        <div class="recharge-btn-wrapper">
          <button 
            class="recharge-btn" 
            :disabled="currentAmount <= 0 || loading"
            @click="handleRecharge"
          >
            {{loading ? '充值中...' : '立即充值'}}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import {infoApi, rechargeApi} from '@/api/index/user'

export default {
  name: 'ScoreView',
  data () {
    return {
      score: 0,
      presetAmounts: [10, 50, 100, 200, 500],
      selectedAmount: 0,
      customAmount: '',
      isCustomAmount: false,
      loading: false
    }
  },
  computed: {
    currentAmount () {
      if (this.isCustomAmount) {
        return parseFloat(this.customAmount) || 0
      }
      return this.selectedAmount
    },
    pointsToGet () {
      return Math.floor(this.currentAmount * 10)
    }
  },
  mounted () {
    this.getUserInfo()
  },
  methods: {
    getUserInfo () {
      this.loading = true
      let userId = this.$store.state.user.userId
      infoApi({id: userId}).then(res => {
        if (res.data) {
          this.score = res.data.score || 0
        }
        this.loading = false
      }).catch(err => {
        console.log(err)
        this.loading = false
      })
    },
    selectAmount (amount) {
      this.selectedAmount = amount
      this.isCustomAmount = false
      this.customAmount = ''
    },
    selectCustomAmount () {
      this.isCustomAmount = true
      this.selectedAmount = 0
      this.customAmount = ''
    },
    onCustomAmountInput () {
      const amount = parseFloat(this.customAmount)
      if (amount < 0.01) {
        this.customAmount = ''
      } else if (amount > 10000) {
        this.customAmount = '10000'
        this.$message.warn('单次充值金额不能超过10000元')
      }
    },
    handleRecharge () {
      if (this.currentAmount <= 0) {
        this.$message.warn('请选择或输入充值金额')
        return
      }
      
      if (this.currentAmount < 0.01) {
        this.$message.warn('充值金额必须大于0.01元')
        return
      }
      
      if (this.currentAmount > 10000) {
        this.$message.warn('单次充值金额不能超过10000元')
        return
      }
      
      const that = this
      this.$confirm({
        title: '确认充值',
        content: `确认充值 ${this.currentAmount} 元，将获得 ${this.pointsToGet} 积分？`,
        onOk () {
          that.loading = true
          rechargeApi({amount: that.currentAmount}).then(res => {
            that.$message.success(`充值成功！获得 ${res.data.points} 积分`)
            that.score = res.data.total_score
            // 重置选择
            that.selectedAmount = 0
            that.isCustomAmount = false
            that.customAmount = ''
            that.loading = false
          }).catch(err => {
            that.$message.error(err.msg || '充值失败')
            that.loading = false
          })
        }
      })
    }
  }
}
</script>
<style scoped lang="less">
.flex-view {
  display: flex;
}

.content-list {
  flex: 1;

  .list-title {
    color: #152844;
    font-weight: 600;
    font-size: 18px;
    height: 48px;
    margin-bottom: 4px;
    border-bottom: 1px solid #cedce4;
  }
}

.my-score-view {
  margin-top: 16px;

  .score-title {
    color: #111111;
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 24px;
  }

  .recharge-section {
    margin-top: 32px;
    padding: 24px;
    background: #f8f9fa;
    border-radius: 8px;

    .section-title {
      color: #152844;
      font-size: 16px;
      font-weight: 600;
      margin-bottom: 16px;
    }

    .amount-buttons {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 20px;

      .amount-btn {
        padding: 10px 20px;
        border: 1px solid #cedce4;
        border-radius: 4px;
        background: #fff;
        color: #152844;
        font-size: 14px;
        cursor: pointer;
        transition: all 0.3s;

        &:hover {
          border-color: #4684e2;
          color: #4684e2;
        }

        &.active {
          border-color: #4684e2;
          background: #4684e2;
          color: #fff;
        }

        &.custom {
          border-style: dashed;
        }
      }
    }

    .custom-input {
      display: flex;
      align-items: center;
      margin-bottom: 20px;

      input {
        flex: 1;
        padding: 10px 12px;
        border: 1px solid #cedce4;
        border-radius: 4px;
        font-size: 14px;
        outline: none;

        &:focus {
          border-color: #4684e2;
        }
      }

      .unit {
        margin-left: 8px;
        color: #152844;
        font-size: 14px;
      }
    }

    .points-preview {
      margin-bottom: 20px;
      padding: 12px;
      background: #e6f7ff;
      border-radius: 4px;
      border-left: 3px solid #4684e2;

      .preview-text {
        color: #152844;
        font-size: 14px;
        margin-bottom: 4px;

        .points-value {
          color: #4684e2;
          font-size: 18px;
          font-weight: 700;
        }
      }

      .preview-note {
        color: #8c8c8c;
        font-size: 12px;
      }
    }

    .recharge-btn-wrapper {
      text-align: center;

      .recharge-btn {
        padding: 12px 48px;
        background: #4684e2;
        color: #fff;
        border: none;
        border-radius: 4px;
        font-size: 16px;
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
}
</style>
