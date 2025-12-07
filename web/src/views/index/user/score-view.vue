<template>
  <div class="content-list">
    <div class="list-title">我的积分</div>
    <div class="my-score-view">
      <!-- 积分余额卡片 -->
      <div class="score-card">
        <div class="score-label">当前积分余额</div>
        <div class="score-value">{{score.toLocaleString()}}</div>
        <div class="score-icon">💰</div>
      </div>
      
      <!-- 充值区域 -->
      <div class="recharge-section">
        <div class="section-header">
          <div class="section-title">选择充值金额</div>
          <div class="section-subtitle">1元 = 10积分</div>
        </div>
        
        <div class="amount-buttons">
          <div 
            v-for="amount in presetAmounts" 
            :key="amount"
            class="amount-btn"
            :class="{ active: selectedAmount === amount }"
            @click="selectAmount(amount)"
          >
            <div class="amount-value">¥{{amount}}</div>
            <div class="amount-points">+{{amount * 10}}积分</div>
          </div>
          <div 
            class="amount-btn custom"
            :class="{ active: isCustomAmount }"
            @click="selectCustomAmount"
          >
            <div class="custom-icon">✏️</div>
            <div class="custom-text">自定义</div>
          </div>
        </div>
        
        <div v-if="isCustomAmount" class="custom-input-wrapper">
          <div class="custom-input-label">请输入充值金额</div>
          <div class="custom-input">
            <span class="currency-symbol">¥</span>
            <input 
              type="number" 
              v-model="customAmount" 
              placeholder="0.00"
              min="0.01"
              max="10000"
              step="0.01"
              @input="onCustomAmountInput"
            />
            <span class="unit">元</span>
          </div>
          <div class="input-hint">单次充值范围：0.01 - 10000元</div>
        </div>
        
        <div v-if="currentAmount > 0" class="points-preview">
          <div class="preview-icon">🎁</div>
          <div class="preview-content">
            <div class="preview-label">充值后将获得</div>
            <div class="preview-text">
              <span class="points-value">{{pointsToGet.toLocaleString()}}</span>
              <span class="points-unit">积分</span>
            </div>
          </div>
        </div>
        
        <div v-if="currentOrder" class="order-info">
          <div class="order-header">
            <span class="order-icon">📋</span>
            <span class="order-title">订单信息</span>
          </div>
          <div class="order-item">
            <span class="label">订单号：</span>
            <span class="value">{{currentOrder.order_no}}</span>
          </div>
          <div class="order-item">
            <span class="label">订单状态：</span>
            <span class="value status-pending">待支付</span>
          </div>
        </div>
        
        <div class="recharge-btn-wrapper">
          <button 
            class="recharge-btn" 
            :disabled="currentAmount <= 0 || loading || paying"
            @click="handleRecharge"
          >
            <span v-if="paying" class="btn-loading">⏳</span>
            <span v-if="loading" class="btn-loading">⏳</span>
            {{paying ? '支付中...' : loading ? '创建订单中...' : currentOrder ? '重新支付' : '立即充值'}}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import {infoApi, rechargeCreateApi, rechargePayApi} from '@/api/index/user'

export default {
  name: 'ScoreView',
  data () {
    return {
      score: 0,
      presetAmounts: [10, 50, 100, 200, 500],
      selectedAmount: 0,
      customAmount: '',
      isCustomAmount: false,
      loading: false,
      paying: false,
      currentOrder: null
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
          that.createOrder()
        }
      })
    },
    createOrder () {
      // 第一步：创建订单
      this.loading = true
      rechargeCreateApi({amount: this.currentAmount}).then(res => {
        this.currentOrder = res.data
        this.loading = false
        // 第二步：自动支付
        this.payOrder()
      }).catch(err => {
        this.$message.error(err.msg || '创建订单失败')
        this.loading = false
      })
    },
    payOrder () {
      // 第二步：支付订单
      if (!this.currentOrder) {
        this.$message.error('订单信息不存在')
        return
      }
      
      this.paying = true
      this.$message.info('正在支付中...', 2)
      
      rechargePayApi({
        order_id: this.currentOrder.order_id,
        order_no: this.currentOrder.order_no,
        simulate_fail: false  // 设置为 true 可以模拟支付失败
      }).then(res => {
        this.paying = false
        this.$message.success(`支付成功！获得 ${res.data.points} 积分`)
        this.score = res.data.total_score
        // 重置选择
        this.selectedAmount = 0
        this.isCustomAmount = false
        this.customAmount = ''
        this.currentOrder = null
      }).catch(err => {
        this.paying = false
        this.$message.error(err.msg || '支付失败')
        // 支付失败后可以重试
        if (this.currentOrder) {
          this.$confirm({
            title: '支付失败',
            content: '是否重新支付？',
            onOk: () => {
              this.payOrder()
            },
            onCancel: () => {
              this.currentOrder = null
            }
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
  margin-top: 20px;

  // 积分余额卡片
  .score-card {
    position: relative;
    padding: 32px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 12px;
    color: #fff;
    margin-bottom: 32px;
    box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
    overflow: hidden;

    &::before {
      content: '';
      position: absolute;
      top: -50%;
      right: -50%;
      width: 200%;
      height: 200%;
      background: radial-gradient(circle, rgba(255, 255, 255, 0.1) 0%, transparent 70%);
      animation: pulse 3s ease-in-out infinite;
    }

    .score-label {
      font-size: 14px;
      opacity: 0.9;
      margin-bottom: 8px;
    }

    .score-value {
      font-size: 48px;
      font-weight: 700;
      line-height: 1.2;
      letter-spacing: -1px;
    }

    .score-icon {
      position: absolute;
      top: 24px;
      right: 24px;
      font-size: 48px;
      opacity: 0.3;
    }
  }

  .recharge-section {
    padding: 32px;
    background: #fff;
    border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);

    .section-header {
      margin-bottom: 24px;
      padding-bottom: 16px;
      border-bottom: 2px solid #f0f0f0;

      .section-title {
        color: #152844;
        font-size: 20px;
        font-weight: 600;
        margin-bottom: 4px;
      }

      .section-subtitle {
        color: #8c8c8c;
        font-size: 13px;
      }
    }

    .amount-buttons {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 16px;
      margin-bottom: 24px;

      @media (max-width: 768px) {
        grid-template-columns: repeat(2, 1fr);
      }

      .amount-btn {
        position: relative;
        padding: 20px 16px;
        border: 2px solid #e8e8e8;
        border-radius: 8px;
        background: #fff;
        cursor: pointer;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        text-align: center;

        &:hover {
          border-color: #4684e2;
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(70, 132, 226, 0.15);
        }

        &.active {
          border-color: #4684e2;
          background: linear-gradient(135deg, #4684e2 0%, #5a9ef5 100%);
          color: #fff;
          box-shadow: 0 4px 16px rgba(70, 132, 226, 0.3);
          transform: translateY(-2px);

          .amount-value {
            color: #fff;
          }

          .amount-points {
            color: rgba(255, 255, 255, 0.9);
          }
        }

        .amount-value {
          font-size: 20px;
          font-weight: 700;
          color: #152844;
          margin-bottom: 4px;
        }

        .amount-points {
          font-size: 12px;
          color: #8c8c8c;
        }

        &.custom {
          border-style: dashed;
          border-color: #d9d9d9;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          min-height: 80px;

          .custom-icon {
            font-size: 24px;
            margin-bottom: 8px;
          }

          .custom-text {
            font-size: 14px;
            color: #8c8c8c;
            font-weight: 500;
          }

          &.active {
            border-color: #4684e2;
            background: linear-gradient(135deg, #4684e2 0%, #5a9ef5 100%);

            .custom-icon,
            .custom-text {
              color: #fff;
            }
          }
        }
      }
    }

    .custom-input-wrapper {
      margin-bottom: 24px;
      padding: 20px;
      background: #f8f9fa;
      border-radius: 8px;

      .custom-input-label {
        font-size: 14px;
        color: #595959;
        margin-bottom: 12px;
        font-weight: 500;
      }

      .custom-input {
        display: flex;
        align-items: center;
        padding: 12px 16px;
        background: #fff;
        border: 2px solid #e8e8e8;
        border-radius: 8px;
        transition: all 0.3s;

        &:focus-within {
          border-color: #4684e2;
          box-shadow: 0 0 0 3px rgba(70, 132, 226, 0.1);
        }

        .currency-symbol {
          font-size: 18px;
          font-weight: 600;
          color: #595959;
          margin-right: 8px;
        }

        input {
          flex: 1;
          border: none;
          outline: none;
          font-size: 18px;
          font-weight: 600;
          color: #152844;

          &::placeholder {
            color: #bfbfbf;
          }
        }

        .unit {
          margin-left: 8px;
          color: #8c8c8c;
          font-size: 14px;
        }
      }

      .input-hint {
        margin-top: 8px;
        font-size: 12px;
        color: #8c8c8c;
      }
    }

    .points-preview {
      display: flex;
      align-items: center;
      margin-bottom: 24px;
      padding: 20px;
      background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
      border-radius: 8px;
      border-left: 4px solid #4684e2;

      .preview-icon {
        font-size: 32px;
        margin-right: 16px;
      }

      .preview-content {
        flex: 1;

        .preview-label {
          font-size: 13px;
          color: #595959;
          margin-bottom: 4px;
        }

        .preview-text {
          display: flex;
          align-items: baseline;

          .points-value {
            color: #4684e2;
            font-size: 28px;
            font-weight: 700;
            margin-right: 4px;
          }

          .points-unit {
            color: #595959;
            font-size: 14px;
          }
        }
      }
    }

    .order-info {
      margin-bottom: 24px;
      padding: 16px 20px;
      background: #fff7e6;
      border-radius: 8px;
      border-left: 4px solid #ffc107;

      .order-header {
        display: flex;
        align-items: center;
        margin-bottom: 12px;

        .order-icon {
          font-size: 18px;
          margin-right: 8px;
        }

        .order-title {
          font-size: 14px;
          font-weight: 600;
          color: #856404;
        }
      }

      .order-item {
        margin-bottom: 8px;
        font-size: 14px;

        &:last-child {
          margin-bottom: 0;
        }

        .label {
          color: #856404;
          font-weight: 500;
        }

        .value {
          color: #856404;
        }

        .status-pending {
          color: #ff9800;
          font-weight: 600;
        }
      }
    }

    .recharge-btn-wrapper {
      text-align: center;
      margin-top: 32px;

      .recharge-btn {
        position: relative;
        padding: 16px 64px;
        background: linear-gradient(135deg, #4684e2 0%, #5a9ef5 100%);
        color: #fff;
        border: none;
        border-radius: 8px;
        font-size: 18px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s;
        box-shadow: 0 4px 12px rgba(70, 132, 226, 0.3);
        min-width: 200px;

        .btn-loading {
          display: inline-block;
          margin-right: 8px;
          animation: spin 1s linear infinite;
        }

        &:hover:not(:disabled) {
          transform: translateY(-2px);
          box-shadow: 0 6px 20px rgba(70, 132, 226, 0.4);
        }

        &:active:not(:disabled) {
          transform: translateY(0);
        }

        &:disabled {
          background: #d9d9d9;
          cursor: not-allowed;
          box-shadow: none;
        }
      }
    }
  }
}

@keyframes pulse {
  0%, 100% {
    opacity: 0.3;
  }
  50% {
    opacity: 0.5;
  }
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}
</style>









