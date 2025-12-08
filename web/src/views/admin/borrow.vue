<template>
  <div class="page-view">
    <!-- 固定在顶部的警告横幅 -->
    <a-alert
      v-if="pendingCount > 0 && !alertClosed"
      :message="`有 ${pendingCount} 条待处理的借阅/还书申请`"
      type="warning"
      show-icon
      closable
      class="pending-alert"
      @close="closeAlert"
    >
      <template slot="description">
        <span>请及时处理待确认的借书申请（状态：待确认借书）和还书申请（状态：待确认还书）</span>
        <a-button type="link" size="small" @click="showPendingOnly" style="padding: 0; margin-left: 8px; font-weight: 600;">
          【点击查看待处理记录】
        </a-button>
      </template>
    </a-alert>
    <div class="table-operation">
      <a-space>
<!--        <a-button type="primary" @click="handleAdd">模拟借书</a-button>-->
      </a-space>
    </div>
    <div class="table-wrap" ref="tableWrap">
      <a-table
        size="middle"
        rowKey="id"
        :loading="loading"
        :columns="columns"
        :data-source="data"
        :scroll="{ x: 'max-content' }"
        :row-selection="rowSelection()"
        :pagination="{
          size: 'default',
          current: page,
          pageSize: pageSize,
          onChange: (current) => page = current,
          pageSizeOptions: ['10', '20', '30', '40'],
          showSizeChanger: true,
          showTotal: (total) => `共${total}条数据`
        }"
        @change="handleTableChange"
      >
        <span slot="price" slot-scope="text, record">
          <template v-if="record.price">
            <div>{{record.price}}元</div>
            <div style="color: #8c8c8c; font-size: 12px;">({{getBorrowPoints(record.price)}}积分)</div>
          </template>
          <template v-else>
            <span style="color: #52c41a;">免费</span>
          </template>
        </span>
        <span slot="status" slot-scope="text, record">
          <template v-if="record.is_overdue">
            <a-tag color="#ff4d4f">逾期</a-tag>
          </template>
          <template v-else-if="text === '0'">
            <a-tag color="#faad14">待确认借书</a-tag>
          </template>
          <template v-else-if="text === '1'">
            <a-tag color="#2db7f5">借出</a-tag>
          </template>
          <template v-else-if="text === '3'">
            <a-tag color="#fa8c16">待确认还书</a-tag>
          </template>
          <template v-else>
            <a-tag color="#87d068">已还</a-tag>
          </template>
        </span>
        <span slot="operation" class="operation" slot-scope="text, record">
          <a-space :size="16">
            <a v-if="record.status === '0'" @click="handleConfirmBorrow(record)">确认借书</a>
            <a v-if="record.status === '3'" @click="handleConfirmReturn(record)">确认还书</a>
            <a v-if="record.status === '1'" @click="handleReturn(record)">还书</a>
            <!-- 延期功能已移至前台系统 -->
            <!-- <a :disabled="record.delayed || record.status === '2'" @click="handleDelay(record)">延期</a> -->
          </a-space>
        </span>
      </a-table>
    </div>
  </div>
</template>

<script>
import {listApi, createApi, updateApi, returnBookApi, confirmBorrowApi, confirmReturnApi} from '@/api/admin/borrow'
// import {delayApi} from '@/api/admin/borrow'  // 延期功能已移至前台系统

export default {
  name: 'Borrow',
  data() {
    return {
      loading: false,
      selectedRowKeys: [],
      data: [],
      pageSize: 10,
      page: 1,
      pendingCount: 0,
      statusFilteredValue: null,  // 状态筛选器的值
      alertClosed: false  // 警告是否已关闭
    }
  },
  computed: {
    columns() {
      return [
        {
          title: '序号',
          dataIndex: 'index',
          key: 'index',
          align: 'center'
        },
        {
          title: '用户',
          dataIndex: 'username',
          key: 'username',
          align: 'center'
        },
        {
          title: '图书',
          dataIndex: 'title',
          key: 'title',
          align: 'center'
        },
        {
          title: '价格',
          dataIndex: 'price',
          key: 'price',
          align: 'center',
          scopedSlots: {customRender: 'price'}
        },
        {
          title: '状态',
          dataIndex: 'status',
          key: 'status',
          align: 'center',
          filters: [
            {text: '待确认借书', value: '0'},
            {text: '借出', value: '1'},
            {text: '已还', value: '2'},
            {text: '待确认还书', value: '3'},
            {text: '待处理（借书+还书）', value: 'pending'}
          ],
          filteredValue: this.statusFilteredValue,
          onFilter: (value, record) => {
            // onFilter会被多次调用，每次传入一个筛选值
            // 如果选择了"待处理"
            if (value === 'pending') {
              return record.status === '0' || record.status === '3'
            }
            // 其他状态直接匹配
            return record.status === value
          },
          scopedSlots: {customRender: 'status'}
        },
        {
          title: '借出时间',
          dataIndex: 'borrow_time',
          key: 'borrow_time',
          align: 'center'
        },
        {
          title: '应还时间',
          dataIndex: 'expect_time',
          key: 'expect_time',
          align: 'center'
        },
        {
          title: '操作',
          dataIndex: 'action',
          align: 'center',
          fixed: 'right',
          width: 140,
          scopedSlots: {customRender: 'operation'}
        }
      ]
    }
  },
  methods: {
    getBorrowPoints(price) {
      // price字段存储的是价格（元），1元=10积分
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
    getList() {
      this.loading = true
      listApi().then(res => {
        this.loading = false
        res.data.forEach((item, index) => {
          item.index = index + 1
        })
        this.data = res.data
        // 计算待处理的记录数（待确认借书 + 待确认还书）
        this.pendingCount = res.data.filter(item => item.status === '0' || item.status === '3').length
        console.log(res)
      })
    },
    rowSelection() {
      return {
        onChange: (selectedRowKeys, selectedRows) => {
          this.selectedRowKeys = selectedRowKeys
        }
      }
    },
    // 显示待处理记录
    showPendingOnly() {
      // 设置筛选器为"待处理"
      this.statusFilteredValue = ['pending']
      this.$message.success('已筛选显示待处理的借阅/还书申请')
      // 滚动到表格顶部
      this.$nextTick(() => {
        const tableWrap = this.$refs.tableWrap
        if (tableWrap) {
          tableWrap.scrollTop = 0
        }
      })
    },
    // 关闭警告
    closeAlert() {
      this.alertClosed = true
    },
    // 处理表格变化（包括筛选、排序、分页）
    handleTableChange(pagination, filters, sorter) {
      console.log('Table change:', { pagination, filters, sorter })
      // 更新筛选值
      if (filters.status && filters.status.length > 0) {
        this.statusFilteredValue = filters.status
      } else {
        this.statusFilteredValue = null
      }
      // 更新分页
      if (pagination) {
        this.page = pagination.current
        this.pageSize = pagination.pageSize
      }
    },
    // 确认借书
    handleConfirmBorrow(record) {
      const that = this
      this.$confirm({
        title: '确定确认借书?',
        onOk() {
          confirmBorrowApi({
            id: record.id
          }).then(res => {
            that.$message.success('确认借书成功')
            that.getList()
          }).catch(err => {
            that.$message.error(err.msg || '确认失败')
          })
        }
      })
    },
    // 确认还书
    handleConfirmReturn(record) {
      const that = this
      this.$confirm({
        title: '确定确认还书?',
        onOk() {
          confirmReturnApi({
            id: record.id
          }).then(res => {
            that.$message.success('确认还书成功')
            that.getList()
          }).catch(err => {
            that.$message.error(err.msg || '确认失败')
          })
        }
      })
    },
    // 还书（管理员直接还书，用于已确认借书的记录）
    handleReturn(record) {
      const that = this
      this.$confirm({
        title: '确定还书?',
        onOk() {
          returnBookApi({
            id: record.id
          }, {
            book: record.book,
            status: '2'
          }).then(res => {
            that.$message.success('还书成功')
            that.getList()
          }).catch(err => {
            that.$message.error(err.msg || '还书失败')
          })
        }
      })
    },
    // 延期功能已移至前台系统
    // handleDelay (record) {
    //   const that = this
    //   this.$confirm({
    //     title: '确定延期?',
    //     content: '延期30天',
    //     onOk () {
    //       delayApi({
    //         id: record.id
    //       }, {}).then(res => {
    //         that.$message.success('延期成功')
    //         that.getList()
    //       }).catch(err => {
    //         that.$message.error(err.msg || '延期失败')
    //       })
    //     }
    //   })
    // }
  },
  mounted() {
    this.getList()
  }
}
</script>

<style lang="less" scoped>
.table-wrap {
  flex: 1;
}

.page-view {
  min-height: 100%;
  background: #FFF;
  padding: 24px;
  display: flex;
  flex-direction: column;
}

.table-operation {
  height: 50px;
  text-align: right;
}

.pending-alert {
  position: sticky;
  top: 0;
  z-index: 100;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}
</style>
