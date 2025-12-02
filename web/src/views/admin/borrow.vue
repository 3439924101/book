<template>
  <div class="page-view">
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
          <template v-else>
            <a-tag :color="text === '1'? '#2db7f5':'#87d068'">
              {{text === '1'? '借出':'已还'}}
            </a-tag>
          </template>
        </span>
        <span slot="operation" class="operation" slot-scope="text, record">
          <a-space :size="16">
            <a :disabled="record.status === '2'" @click="handleReturn(record)">还书</a>
            <!-- 延期功能已移至前台系统 -->
            <!-- <a :disabled="record.delayed || record.status === '2'" @click="handleDelay(record)">延期</a> -->
          </a-space>
        </span>
      </a-table>
    </div>
  </div>
</template>

<script>
import {listApi, createApi, updateApi, returnBookApi} from '@/api/admin/borrow'
// import {delayApi} from '@/api/admin/borrow'  // 延期功能已移至前台系统

const columns = [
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
      {text: '借出', value: '1'},
      {text: '已还', value: '2'}
    ],
    onFilter: (value, record) => record.status.includes(value),
    // customRender: (text) => text === '1' ? '借出' : '已还'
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

export default {
  name: 'Borrow',
  data() {
    return {
      loading: false,
      selectedRowKeys: [],
      columns,
      data: [],
      pageSize: 10,
      page: 1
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
    // 还书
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
</style>
