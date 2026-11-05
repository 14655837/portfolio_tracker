from PySide6.QtWidgets import QTableView
from PySide6.QtCore import Qt, QAbstractTableModel
from PySide6.QtGui import QColor

class TableModelDF(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data

    def data(self, index, role):
        if role == Qt.DisplayRole:
            value = self._data.iloc[index.row(), index.column()]
            return str(value)
        else:
            return None

    def rowCount(self, index):
        return len(self._data)

    def columnCount(self, index):
        return len(self._data.columns)

    def headerData(self, section, orientation, role):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self._data.columns[section])
            else:
                return str(self._data.index[section])
        return None

    def set_data(self, data):
        self.beginResetModel()
        self._data = data
        self.endResetModel()

class TableModelDFAdjustedProfit(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data

    def data(self, index, role):
        if role == Qt.DisplayRole:
            value = self._data.iloc[index.row(), index.column()]
            return str(value)
        if role == Qt.ItemDataRole.ForegroundRole:
            column_name = self._data.columns[index.column()]
            if column_name in ("Profit"):
                value = self._data.iloc[index.row(), index.column()]
                profit, _, _ = value.split(" ")
                profit = float(profit)
                if profit < 0:
                    return QColor("red")
                elif profit > 0:
                    return QColor("green")
                else:
                    return QColor("black")
        else:
            return None

    def rowCount(self, index):
        return len(self._data)

    def columnCount(self, index):
        return len(self._data.columns)

    def headerData(self, section, orientation, role):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self._data.columns[section])
            else:
                return str(self._data.index[section])
        return None

    def set_data(self, data):
        self.beginResetModel()
        self._data = data
        self.endResetModel()

class TableModelDF_profits(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data

    def data(self, index, role):
        if role == Qt.DisplayRole:
            value = self._data.iloc[index.row(), index.column()]
            return str(value)
        if role == Qt.ItemDataRole.ForegroundRole:
            column_name = self._data.columns[index.column()]
            if column_name in ("Profit", "Profit in %"):
                value = self._data.iloc[index.row(), index.column()]
                profit = float(value)
                if profit < 0:
                    return QColor("red")
                elif profit > 0:
                    return QColor("green")
                else:
                    return QColor("black")
        else:
            return None

    def rowCount(self, index):
        return len(self._data)

    def columnCount(self, index):
        return len(self._data.columns)

    def headerData(self, section, orientation, role):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self._data.columns[section])
            else:
                return str(self._data.index[section])
        return None

    def set_data(self, data):
        self.beginResetModel()
        self._data = data
        self.endResetModel()

class TableModelLists(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data

    def data(self, index, role):
        if role == Qt.DisplayRole:
            if index.column() == 1:
                return str(self._data[index.row()][1])
            else:
                return self._data[index.row()][index.column()]
            
        if role == Qt.ItemDataRole.ForegroundRole:
            if index.column() == 1:
                raw_value = self._data[index.row()][1]
                if isinstance(raw_value, (float, int)) or (isinstance(raw_value, str) and raw_value.replace('.', '', 1).lstrip('-').isnumeric()):
                    value = float(self._data[index.row()][1])
                    if value < 0:
                        return QColor("red")
                    elif value > 0:
                        return QColor("green")
                    else:
                        return QColor("black")

    def rowCount(self, index):
        return len(self._data)

    def columnCount(self, index):
        return len(self._data[0])

    def headerData(self, section, orientation, role):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return ["Performance", "EUR"][section]

        return None

    def set_data(self, data):
        self.beginResetModel()
        self._data = data
        self.endResetModel()

class Table_four_items(QTableView):
    def resizeEvent(self, event):
        super().resizeEvent(event)
        total_width = self.window().width()
        self.setColumnWidth(0, 0.2 * int(total_width))
        self.setColumnWidth(1, 0.2 * int(total_width))
        self.setColumnWidth(2, 0.2 * int(total_width))
        self.setColumnWidth(3, 0.2 * int(total_width))

class Table_two_items_75_25(QTableView):
    def resizeEvent(self, event):
        super().resizeEvent(event)
        total_width = self.window().width()
        self.setColumnWidth(0, int(0.75 * total_width))
        self.setColumnWidth(1, 0.25 * int(total_width))

class Table_three_items(QTableView):
    def resizeEvent(self, event):
        super().resizeEvent(event)
        total_width = self.window().width()
        self.setColumnWidth(0, int(0.33 * total_width))
        self.setColumnWidth(1, 0.33 * int(total_width))
        self.setColumnWidth(2, 0.33 * int(total_width))
