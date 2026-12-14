
import { useEffect, useState } from 'react'
import api from '../../api/axios'

function ComplaintManagement() {
  const [activeTab, setActiveTab] = useState('categories')
  const [categories, setCategories] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [showCategoryForm, setShowCategoryForm] = useState(false)
  const [editingCategory, setEditingCategory] = useState(null)
  const [categoryName, setCategoryName] = useState('')
  const [sortOrder, setSortOrder] = useState(0)
  const [saving, setSaving] = useState(false)
  const [items, setItems] = useState([])
  const [showItemForm, setShowItemForm] = useState(false)
  const [editingItem, setEditingItem] = useState(null)
  const [itemCategory, setItemCategory] = useState('')
  const [itemName, setItemName] = useState('')
  const [malayalamName, setMalayalamName] = useState('')
  const [itemLoading, setItemLoading] = useState(false)
  const [mappings, setMappings] = useState([])
  const [services, setServices] = useState([])

  const [showMappingForm, setShowMappingForm] = useState(false)
  const [editingMapping, setEditingMapping] = useState(null)

  const [mappingComplaint, setMappingComplaint] = useState('')
  const [mappingService, setMappingService] = useState('')
  const [mappingType, setMappingType] = useState('SUGGEST')

  const [mappingLoading, setMappingLoading] = useState(false)
  const tabs = [
    { id: 'categories', label: 'Complaint Categories' },
    { id: 'items', label: 'Complaint Items' },
    { id: 'mappings', label: 'Service Mapping' },
  ]

  const fetchCategories = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await api.get('/workshop/complaint-categories/')
      setCategories(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Failed to load complaint categories.'
      )
    } finally {
      setLoading(false)
    }
  }

  const fetchItems = async () => {
    try {
        setItemLoading(true)
        setError('')

        const response = await api.get('/workshop/complaint-items/')
        setItems(response.data)
    } catch (err) {
        setError(
        err.response?.data?.detail ||
        'Failed to load complaint items.'
        )
    } finally {
        setItemLoading(false)
    }
    }
  const fetchMappings = async () => {
    try {
        setMappingLoading(true)
        setError('')

        const response = await api.get('/workshop/complaint-service-maps/')
        setMappings(response.data)
    } catch (err) {
        setError(
        err.response?.data?.detail ||
        'Failed to load complaint service mappings.'
        )
    } finally {
        setMappingLoading(false)
    }
    }

  const fetchServices = async () => {
    try {
        const response = await api.get('/workshop/service-items/')
        setServices(response.data)
    } catch (err) {
        setError(
        err.response?.data?.detail ||
        'Failed to load service items.'
        )
    }
    }
  const resetCategoryForm = () => {
    setShowCategoryForm(false)
    setEditingCategory(null)
    setCategoryName('')
    setSortOrder(0)
    }

  const handleCategorySubmit = async (e) => {
    e.preventDefault()

    try {
        setSaving(true)
        setError('')

        const data = {
        name: categoryName.trim(),
        sort_order: Number(sortOrder),
        }

        if (editingCategory) {
        await api.patch(
            `/workshop/complaint-categories/${editingCategory.id}/`,
            data
        )
        } else {
        await api.post('/workshop/complaint-categories/', data)
        }

        resetCategoryForm()
        await fetchCategories()
      } catch (err) {
        setError(
        err.response?.data?.name?.[0] ||
        err.response?.data?.detail ||
        'Failed to save complaint category.'
        )
      } finally {
        setSaving(false)
    }
    }

  const handleEditCategory = (category) => {
    setEditingCategory(category)
    setCategoryName(category.name)
    setSortOrder(category.sort_order)
    setShowCategoryForm(true)
    }

  const handleToggleCategory = async (category) => {
    try {
        await api.patch(
        `/workshop/complaint-categories/${category.id}/`,
        { is_active: !category.is_active }
        )

        await fetchCategories()
    } catch {
        setError('Failed to update category status.')
    }
    }

  const handleDeleteCategory = async (category) => {
    if (!window.confirm(`Delete "${category.name}"?`)) return

    try {
        await api.delete(
        `/workshop/complaint-categories/${category.id}/delete/`
        )

        await fetchCategories()
    } catch {
        setError('Failed to delete complaint category.')
    }
}

  const resetItemForm = () => {
  setShowItemForm(false)
  setEditingItem(null)
  setItemCategory('')
  setItemName('')
  setMalayalamName('')
}

const handleItemSubmit = async (e) => {
  e.preventDefault()

  try {
    setSaving(true)
    setError('')

    const data = {
      category: Number(itemCategory),
      name: itemName.trim(),
      malayalam_name: malayalamName.trim(),
    }

    if (editingItem) {
      await api.patch(
        `/workshop/complaint-items/${editingItem.id}/`,
        data
      )
    } else {
      await api.post('/workshop/complaint-items/', data)
    }

    resetItemForm()
    await fetchItems()
  } catch (err) {
    setError(
      err.response?.data?.name?.[0] ||
      err.response?.data?.detail ||
      'Failed to save complaint item.'
    )
  } finally {
    setSaving(false)
  }
}

const handleEditItem = (item) => {
  setEditingItem(item)
  setItemCategory(String(item.category))
  setItemName(item.name)
  setMalayalamName(item.malayalam_name || '')
  setShowItemForm(true)
}

const handleToggleItem = async (item) => {
  try {
    await api.patch(
      `/workshop/complaint-items/${item.id}/`,
      { is_active: !item.is_active }
    )

    await fetchItems()
  } catch {
    setError('Failed to update complaint item status.')
  }
}

const handleDeleteItem = async (item) => {
  if (!window.confirm(`Delete "${item.name}"?`)) return

  try {
    await api.delete(
      `/workshop/complaint-items/${item.id}/delete/`
    )

    await fetchItems()
  } catch {
    setError('Failed to delete complaint item.')
  }
}
 const resetMappingForm = () => {
  setShowMappingForm(false)
  setEditingMapping(null)
  setMappingComplaint('')
  setMappingService('')
  setMappingType('SUGGEST')
}

const handleMappingSubmit = async (e) => {
  e.preventDefault()

  try {
    setSaving(true)
    setError('')

    const data = {
      complaint_item: Number(mappingComplaint),
      service_item: Number(mappingService),
      mapping_type: mappingType,
    }

    if (editingMapping) {
      await api.patch(
        `/workshop/complaint-service-maps/${editingMapping.id}/`,
        data
      )
    } else {
      await api.post('/workshop/complaint-service-maps/', data)
    }

    resetMappingForm()
    await fetchMappings()
  } catch (err) {
    setError(
      err.response?.data?.detail ||
      err.response?.data?.non_field_errors?.[0] ||
      'Failed to save complaint service mapping.'
    )
  } finally {
    setSaving(false)
  }
}

const handleEditMapping = (mapping) => {
  setEditingMapping(mapping)
  setMappingComplaint(String(mapping.complaint_item))
  setMappingService(String(mapping.service_item))
  setMappingType(mapping.mapping_type)
  setShowMappingForm(true)
}

const handleToggleMapping = async (mapping) => {
  try {
    await api.patch(
      `/workshop/complaint-service-maps/${mapping.id}/`,
      { is_active: !mapping.is_active }
    )
    await fetchMappings()
  } catch {
    setError('Failed to update mapping status.')
  }
}

const handleDeleteMapping = async (mapping) => {
  if (!window.confirm('Delete this complaint service mapping?')) return

  try {
    await api.delete(
      `/workshop/complaint-service-maps/${mapping.id}/delete/`
    )
    await fetchMappings()
  } catch {
    setError('Failed to delete complaint service mapping.')
  }
}


    useEffect(() => {
      let cancelled = false

      Promise.resolve().then(() => {
        if (cancelled) return

        if (activeTab === 'categories') {
          fetchCategories()
        }

        if (activeTab === 'items') {
          fetchCategories()
          fetchItems()
        }

        if (activeTab === 'mappings') {
          fetchCategories()
          fetchItems()
          fetchServices()
          fetchMappings()
        }
      })

      return () => {
        cancelled = true
      }
    }, [activeTab])

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-800">
          Complaint Management
        </h1>
        <p className="mt-1 text-sm text-gray-500">
          Manage customer complaints and their related services.
        </p>
      </div>

      <div className="mb-6 flex flex-wrap gap-2 border-b">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            type="button"
            onClick={() => setActiveTab(tab.id)}
            className={`px-4 py-3 text-sm font-medium ${
              activeTab === tab.id
                ? 'border-b-2 border-blue-600 text-blue-600'
                : 'text-gray-500 hover:text-gray-800'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="rounded-lg border border-gray-200 bg-white p-6">
        {activeTab === 'categories' && (
            <div>
                <div className="mb-5 flex items-center justify-between">
                <div>
                    <h2 className="text-lg font-semibold text-gray-800">
                    Complaint Categories
                    </h2>
                    <p className="text-sm text-gray-500">
                    Organize customer complaints into categories.
                    </p>
                </div>

                <button
                    onClick={() => {
                    resetCategoryForm()
                    setShowCategoryForm(true)
                    }}
                    className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
                >
                    + Add Category
                </button>
                </div>

                {error && (
                <p className="mb-4 text-sm text-red-600">{error}</p>
                )}

                {showCategoryForm && (
                <form
                    onSubmit={handleCategorySubmit}
                    className="mb-6 rounded-lg border border-gray-200 bg-gray-50 p-5"
                >
                    <h3 className="mb-4 font-semibold">
                    {editingCategory ? 'Edit Category' : 'Add Category'}
                    </h3>

                    <div className="grid gap-4 md:grid-cols-2">
                    <div>
                        <label className="mb-1 block text-sm font-medium">
                        Category Name
                        </label>
                        <input
                        type="text"
                        value={categoryName}
                        onChange={(e) => setCategoryName(e.target.value)}
                        required
                        maxLength={100}
                        className="w-full rounded-lg border border-gray-300 px-3 py-2"
                        placeholder="e.g. Engine"
                        />
                    </div>

                    <div>
                        <label className="mb-1 block text-sm font-medium">
                        Sort Order
                        </label>
                        <input
                        type="number"
                        min="0"
                        value={sortOrder}
                        onChange={(e) => setSortOrder(e.target.value)}
                        className="w-full rounded-lg border border-gray-300 px-3 py-2"
                        />
                    </div>
                    </div>

                    <div className="mt-4 flex gap-2">
                    <button
                        type="submit"
                        disabled={saving}
                        className="rounded-lg bg-blue-600 px-4 py-2 text-sm text-white disabled:opacity-50"
                    >
                        {saving ? 'Saving...' : 'Save Category'}
                    </button>

                    <button
                        type="button"
                        onClick={resetCategoryForm}
                        className="rounded-lg border border-gray-300 px-4 py-2 text-sm"
                    >
                        Cancel
                    </button>
                    </div>
                </form>
                )}

                {loading ? (
                <p className="py-6 text-center text-gray-500">
                    Loading categories...
                </p>
                ) : categories.length === 0 ? (
                <p className="py-6 text-center text-gray-500">
                    No complaint categories found.
                </p>
                ) : (
                <div className="overflow-x-auto">
                    <table className="w-full text-left text-sm">
                    <thead className="bg-gray-50 text-gray-600">
                        <tr>
                        <th className="px-4 py-3">Category</th>
                        <th className="px-4 py-3">Sort Order</th>
                        <th className="px-4 py-3">Status</th>
                        <th className="px-4 py-3">Actions</th>
                        </tr>
                    </thead>

                    <tbody className="divide-y">
                        {categories.map((category) => (
                        <tr key={category.id}>
                            <td className="px-4 py-3 font-medium">
                            {category.name}
                            </td>

                            <td className="px-4 py-3">
                            {category.sort_order}
                            </td>

                            <td className="px-4 py-3">
                            <span className={
                                category.is_active
                                ? 'rounded-full bg-green-100 px-2 py-1 text-xs text-green-700'
                                : 'rounded-full bg-gray-100 px-2 py-1 text-xs text-gray-600'
                            }>
                                {category.is_active ? 'Active' : 'Inactive'}
                            </span>
                            </td>

                            <td className="px-4 py-3">
                            <div className="flex flex-wrap gap-3">
                                <button
                                onClick={() => handleEditCategory(category)}
                                className="text-blue-600 hover:underline"
                                >
                                Edit
                                </button>

                                <button
                                onClick={() => handleToggleCategory(category)}
                                className="text-amber-600 hover:underline"
                                >
                                {category.is_active ? 'Deactivate' : 'Activate'}
                                </button>

                                <button
                                onClick={() => handleDeleteCategory(category)}
                                className="text-red-600 hover:underline"
                                >
                                Delete
                                </button>
                            </div>
                            </td>
                        </tr>
                        ))}
                    </tbody>
                    </table>
                </div>
                )}
            </div>
            )}

        {activeTab === 'items' && (
            <div>
                <div className="mb-5 flex items-center justify-between">
                <div>
                    <h2 className="text-lg font-semibold text-gray-800">
                    Complaint Items
                    </h2>
                    <p className="text-sm text-gray-500">
                    Manage customer complaints in English and Malayalam.
                    </p>
                </div>

                <button
                    onClick={() => {
                    resetItemForm()
                    setShowItemForm(true)
                    }}
                    className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
                >
                    + Add Complaint
                </button>
                </div>

                {error && (
                <p className="mb-4 text-sm text-red-600">{error}</p>
                )}

                {showItemForm && (
                <form
                    onSubmit={handleItemSubmit}
                    className="mb-6 rounded-lg border border-gray-200 bg-gray-50 p-5"
                >
                    <h3 className="mb-4 font-semibold">
                    {editingItem ? 'Edit Complaint' : 'Add Complaint'}
                    </h3>

                    <div className="grid gap-4 md:grid-cols-2">
                    <div className="md:col-span-2">
                        <label className="mb-1 block text-sm font-medium">
                        Complaint Category
                        </label>

                        <select
                        value={itemCategory}
                        onChange={(e) => setItemCategory(e.target.value)}
                        required
                        className="w-full rounded-lg border border-gray-300 px-3 py-2"
                        >
                        <option value="">Select Category</option>

                        {categories
                            .filter((category) => category.is_active)
                            .map((category) => (
                            <option key={category.id} value={category.id}>
                                {category.name}
                            </option>
                            ))}
                        </select>
                    </div>

                    <div>
                        <label className="mb-1 block text-sm font-medium">
                        Complaint Name (English)
                        </label>

                        <input
                        type="text"
                        value={itemName}
                        onChange={(e) => setItemName(e.target.value)}
                        required
                        maxLength={200}
                        placeholder="e.g. Engine Noise"
                        className="w-full rounded-lg border border-gray-300 px-3 py-2"
                        />
                    </div>

                    <div>
                        <label className="mb-1 block text-sm font-medium">
                        Complaint Name (Malayalam)
                        </label>

                        <input
                        type="text"
                        value={malayalamName}
                        onChange={(e) => setMalayalamName(e.target.value)}
                        maxLength={200}
                        placeholder="e.g. എഞ്ചിൻ ശബ്ദം"
                        className="w-full rounded-lg border border-gray-300 px-3 py-2"
                        />
                    </div>
                    </div>

                    <div className="mt-4 flex gap-2">
                    <button
                        type="submit"
                        disabled={saving}
                        className="rounded-lg bg-blue-600 px-4 py-2 text-sm text-white disabled:opacity-50"
                    >
                        {saving ? 'Saving...' : 'Save Complaint'}
                    </button>

                    <button
                        type="button"
                        onClick={resetItemForm}
                        className="rounded-lg border border-gray-300 px-4 py-2 text-sm"
                    >
                        Cancel
                    </button>
                    </div>
                </form>
                )}

                {itemLoading ? (
                <p className="py-6 text-center text-gray-500">
                    Loading complaints...
                </p>
                ) : items.length === 0 ? (
                <p className="py-6 text-center text-gray-500">
                    No complaint items found.
                </p>
                ) : (
                <div className="overflow-x-auto">
                    <table className="w-full text-left text-sm">
                    <thead className="bg-gray-50 text-gray-600">
                        <tr>
                        <th className="px-4 py-3">Category</th>
                        <th className="px-4 py-3">English Name</th>
                        <th className="px-4 py-3">Malayalam Name</th>
                        <th className="px-4 py-3">Status</th>
                        <th className="px-4 py-3">Actions</th>
                        </tr>
                    </thead>

                    <tbody className="divide-y">
                        {items.map((item) => (
                        <tr key={item.id}>
                            <td className="px-4 py-3">
                            {item.category_name}
                            </td>

                            <td className="px-4 py-3 font-medium">
                            {item.name}
                            </td>

                            <td className="px-4 py-3">
                            {item.malayalam_name || '—'}
                            </td>

                            <td className="px-4 py-3">
                            <span className={
                                item.is_active
                                ? 'rounded-full bg-green-100 px-2 py-1 text-xs text-green-700'
                                : 'rounded-full bg-gray-100 px-2 py-1 text-xs text-gray-600'
                            }>
                                {item.is_active ? 'Active' : 'Inactive'}
                            </span>
                            </td>

                            <td className="px-4 py-3">
                            <div className="flex flex-wrap gap-3">
                                <button
                                onClick={() => handleEditItem(item)}
                                className="text-blue-600 hover:underline"
                                >
                                Edit
                                </button>

                                <button
                                onClick={() => handleToggleItem(item)}
                                className="text-amber-600 hover:underline"
                                >
                                {item.is_active ? 'Deactivate' : 'Activate'}
                                </button>

                                <button
                                onClick={() => handleDeleteItem(item)}
                                className="text-red-600 hover:underline"
                                >
                                Delete
                                </button>
                            </div>
                            </td>
                        </tr>
                        ))}
                    </tbody>
                    </table>
                </div>
                )}
            </div>
            )}

                {activeTab === 'mappings' && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold">
                Complaint Service Mapping
              </h2>

              <button
                type="button"
                onClick={() => {
                  resetMappingForm()
                  setShowMappingForm(true)
                }}
                className="rounded-lg bg-blue-600 px-4 py-2 text-white hover:bg-blue-700"
              >
                Add Mapping
              </button>
            </div>

            {error && (
              <p className="text-sm text-red-600">{error}</p>
            )}

            {showMappingForm && (
              <form
                onSubmit={handleMappingSubmit}
                className="space-y-4 rounded-lg border bg-white p-5"
              >
                <h3 className="text-lg font-semibold">
                  {editingMapping ? 'Edit Mapping' : 'Add New Mapping'}
                </h3>

                <div>
                  <label className="mb-1 block text-sm font-medium">
                    Complaint Item
                  </label>

                  <select
                    value={mappingComplaint}
                    onChange={(e) => setMappingComplaint(e.target.value)}
                    required
                    className="w-full rounded-lg border px-3 py-2"
                  >
                    <option value="">Select Complaint</option>

                    {items
                      .filter((item) => item.is_active)
                      .map((item) => (
                        <option key={item.id} value={item.id}>
                          {item.name} ({item.category_name})
                        </option>
                      ))}
                  </select>
                </div>

                <div>
                  <label className="mb-1 block text-sm font-medium">
                    Service Item
                  </label>

                  <select
                    value={mappingService}
                    onChange={(e) => setMappingService(e.target.value)}
                    required
                    className="w-full rounded-lg border px-3 py-2"
                  >
                    <option value="">Select Service</option>

                    {services
                      .filter((service) => service.is_active)
                      .map((service) => (
                        <option key={service.id} value={service.id}>
                          {service.name}
                        </option>
                      ))}
                  </select>
                </div>

                <div>
                  <label className="mb-1 block text-sm font-medium">
                    Mapping Type
                  </label>

                  <select
                    value={mappingType}
                    onChange={(e) => setMappingType(e.target.value)}
                    required
                    className="w-full rounded-lg border px-3 py-2"
                  >
                    <option value="AUTO_ADD">Auto Add</option>
                    <option value="SUGGEST">Suggest</option>
                  </select>
                </div>

                <div className="flex gap-3">
                  <button
                    type="submit"
                    disabled={saving}
                    className="rounded-lg bg-blue-600 px-4 py-2 text-white hover:bg-blue-700 disabled:opacity-50"
                  >
                    {saving
                      ? 'Saving...'
                      : editingMapping
                        ? 'Update Mapping'
                        : 'Save Mapping'}
                  </button>

                  <button
                    type="button"
                    onClick={resetMappingForm}
                    className="rounded-lg border px-4 py-2 hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                </div>
              </form>
            )}

            <div className="overflow-x-auto rounded-lg border bg-white">
              {mappingLoading ? (
                <p className="p-5 text-center">
                  Loading mappings...
                </p>
              ) : mappings.length === 0 ? (
                <p className="p-5 text-center text-gray-500">
                  No complaint service mappings found.
                </p>
              ) : (
                <table className="w-full text-left text-sm">
                  <thead className="bg-gray-100">
                    <tr>
                      <th className="p-3">Complaint</th>
                      <th className="p-3">Service</th>
                      <th className="p-3">Mapping Type</th>
                      <th className="p-3">Status</th>
                      <th className="p-3">Actions</th>
                    </tr>
                  </thead>

                  <tbody>
                    {mappings.map((mapping) => (
                      <tr key={mapping.id} className="border-t">
                        <td className="p-3">
                          {mapping.complaint_name}
                        </td>

                        <td className="p-3">
                          {mapping.service_name}
                        </td>

                        <td className="p-3">
                          {mapping.mapping_type_display}
                        </td>

                        <td className="p-3">
                          {mapping.is_active ? 'Active' : 'Inactive'}
                        </td>

                        <td className="p-3">
                          <div className="flex flex-wrap gap-3">
                            <button
                              type="button"
                              onClick={() => handleEditMapping(mapping)}
                              className="text-blue-600 hover:underline"
                            >
                              Edit
                            </button>

                            <button
                              type="button"
                              onClick={() => handleToggleMapping(mapping)}
                              className="text-orange-600 hover:underline"
                            >
                              {mapping.is_active
                                ? 'Deactivate'
                                : 'Activate'}
                            </button>

                            <button
                              type="button"
                              onClick={() => handleDeleteMapping(mapping)}
                              className="text-red-600 hover:underline"
                            >
                              Delete
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default ComplaintManagement

